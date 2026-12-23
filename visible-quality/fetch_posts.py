#!/usr/bin/env python3
"""Fetch new posts from visible-quality.blogspot.com into this archive.

Reads the public Blogger JSON feed (full post content, no login needed), and for
every post that is not yet in the archive (matched on the `source:` URL in the
front matter of existing files) it:

  * converts the post HTML to Markdown,
  * downloads in-post images into `_images/` and points the Markdown at them,
  * picks a theme folder (title keywords, then Blogger label, else
    general-and-reflections) and writes `<theme>/YYYY-MM-DD-<slug>.md`,

then regenerates every theme README index and updates the counts and the
"Last ingested" date in the top-level README.

Only the Python standard library is used.

Usage:
  python3 fetch_posts.py              # add new posts, refresh indexes
  python3 fetch_posts.py --dry-run    # list what would be added, write nothing
  python3 fetch_posts.py --force      # re-fetch and overwrite posts already archived
  python3 fetch_posts.py --index-only # only regenerate the READMEs from files on disk
"""

import argparse
import datetime as dt
import hashlib
import html
import json
import mimetypes
import os
import re
import sys
import urllib.parse
import subprocess
import tempfile
from html.parser import HTMLParser

BLOG = "https://visible-quality.blogspot.com"
BLOG_NAME = "A Seasoned Tester's Crystal Ball"
FEED = BLOG + "/feeds/posts/default?alt=json&max-results=150&start-index={start}"
HERE = os.path.dirname(os.path.abspath(__file__))
IMAGES = os.path.join(HERE, "_images")
UA = "Mozilla/5.0 (archive fetcher)"

THEMES = {  # folder -> README title, in the order of the top-level README table
    "ensemble-and-pair-testing": "Ensemble & Pair Testing",
    "public-speaking-and-conferences": "Public Speaking & Conferences",
    "test-automation": "Test Automation",
    "exploratory-testing": "Exploratory Testing",
    "career-and-recruiting": "Career & Recruiting",
    "programming-and-technical": "Programming & Technical",
    "leadership-and-management": "Leadership & Management",
    "community-diversity-and-voice": "Community, Diversity & Voice",
    "agile-teams-and-process": "Agile, Teams & Process",
    "testing-craft-and-skills": "Testing Craft & Skills",
    "general-and-reflections": "General & Reflections",
}

# Title keyword rules, checked in order; first match wins.
TITLE_RULES = [
    ("ensemble-and-pair-testing", r"\b(mob|mobbing|ensemble|pair(ing)?|strong[- ]style|driver|navigator)\b"),
    ("public-speaking-and-conferences", r"\b(talk|talks|keynote|speak(er|ers|ing)?|conference|cfp|abstract|stage|webinar|meetup)\b"),
    ("test-automation", r"\b(automat\w*|selenium|playwright|webdriver|ci/?cd|pipeline|continuous (delivery|deployment|release)|unit test\w*|approval test\w*)\b"),
    ("exploratory-testing", r"\b(explor\w*|charter\w*|session[- ]based|heuristic\w*|note-?taking|mind ?maps?)\b"),
    ("career-and-recruiting", r"\b(hir(e|ing)|recruit\w*|interview\w*|career|job|salary|salaries|contracting|title)\b"),
    ("programming-and-technical", r"\b(programm\w*|code|coding|developer\w*|code review|refactor\w*)\b"),
    ("leadership-and-management", r"\b(manag\w*|leader\w*|coach\w*|mentor\w*|metrics?|strategy)\b"),
    ("community-diversity-and-voice", r"\b(diversity|gender|women|psychological safety|voice|heard)\b"),
    ("agile-teams-and-process", r"\b(agile|scrum|team\w*|retro\w*|definition of done|kanban|process)\b"),
    ("testing-craft-and-skills", r"\b(test\w*|bugs?|quality|tester\w*)\b"),
]
LABEL_RULES = {
    "Mobbing": "ensemble-and-pair-testing",
    "Pairing": "ensemble-and-pair-testing",
    "Public Speaking": "public-speaking-and-conferences",
    "Test Automation": "test-automation",
    "Approval Testing": "test-automation",
    "Exploratory Testing": "exploratory-testing",
    "Recruiting": "career-and-recruiting",
    "Programming": "programming-and-technical",
    "Agile": "agile-teams-and-process",
}


# --------------------------------------------------------------------------- HTTP

def get(url):
    """Fetch with curl (python.org builds on macOS often lack a CA bundle)."""
    with tempfile.NamedTemporaryFile() as tmp:
        r = subprocess.run(["curl", "-sSL", "--fail", "--max-time", "60", "-A", UA,
                            "-o", tmp.name, "-w", "%{content_type}", url],
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr.strip() or f"curl exit {r.returncode}")
        return open(tmp.name, "rb").read(), r.stdout


def fetch_feed():
    entries, start = [], 1
    while True:
        data = json.loads(get(FEED.format(start=start))[0])["feed"]
        batch = data.get("entry", [])
        entries.extend(batch)
        total = int(data["openSearch$totalResults"]["$t"])
        start += len(batch)
        if not batch or start > total:
            return entries


# ------------------------------------------------------------- HTML -> Markdown

VOID = {"br", "img", "hr", "input", "meta", "link", "wbr", "source", "col", "area", "embed", "param"}
BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li", "blockquote", "pre",
         "hr", "table", "thead", "tbody", "tfoot", "tr", "td", "th", "figure", "figcaption",
         "section", "article", "header", "footer", "center", "dl", "dt", "dd", "iframe", "caption"}
DROP = {"script", "style", "noscript", "head", "title", "form", "button", "svg"}


class Node:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs or {}), parent, []


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("root")

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def esc(text):
    text = text.replace("\\", "\\\\").replace("*", "\\*").replace("`", "\\`")
    return re.sub(r"^(\s*)([#>+-]|\d+\.)(\s)", r"\1\\\2\3", text)


class Converter:
    def __init__(self, image_map):
        self.image_map = image_map  # remote url -> local relative path

    def src(self, url):
        return self.image_map.get(url, url)

    # inline -----------------------------------------------------------------
    def inline(self, nodes, pre=False):
        out = []
        for n in nodes:
            if isinstance(n, str):
                out.append(n if pre else esc(re.sub(r"\s+", " ", n)))
                continue
            t = n.tag
            if t in DROP:
                continue
            if t == "br":
                out.append("  \n")
            elif t == "img":
                src = n.attrs.get("src") or ""
                if src:
                    alt = (n.attrs.get("alt") or "").replace("]", "\\]")
                    out.append(f"![{alt}]({self.src(src)})")
            elif t == "a":
                inner = self.inline(n.children, pre)
                href = n.attrs.get("href")
                if href and inner.strip():
                    href = self.src(href).replace(" ", "%20").replace(")", "%29")
                    lead, core, trail = split_ws(inner)
                    out.append(f"{lead}[{core}]({href}){trail}")
                else:
                    out.append(inner)
            elif t in ("em", "i", "strong", "b", "s", "strike", "del"):
                mark = {"em": "*", "i": "*", "strong": "**", "b": "**"}.get(t, "~~")
                lead, core, trail = split_ws(self.inline(n.children, pre))
                out.append(f"{lead}{mark}{core}{mark}{trail}" if core else lead + trail)
            elif t in ("code", "tt", "kbd"):
                text = text_of(n)
                out.append(f"`{text}`" if text.strip() else text)
            elif t == "iframe":
                out.append(self.iframe(n))
            elif t in BLOCK:
                out.append(" " + self.inline(n.children, pre) + " ")
            else:
                out.append(self.inline(n.children, pre))
        return "".join(out)

    def iframe(self, n):
        src = n.attrs.get("src", "")
        return f'<iframe src="{html.escape(src)}"></iframe>' if src else ""

    # blocks -----------------------------------------------------------------
    def blocks(self, nodes):
        """Render a list of nodes as Markdown blocks separated by blank lines."""
        out, run = [], []

        def flush():
            text = self.inline(run).strip()
            text = re.sub(r"[ \t]*  \n[ \t]*", "  \n", text)
            if text:
                out.append(text)
            run.clear()

        for n in nodes:
            if isinstance(n, Node) and n.tag in BLOCK and n.tag not in DROP:
                flush()
                b = self.block(n)
                if b.strip():
                    out.append(b)
            else:
                run.append(n)
        flush()
        return "\n\n".join(out)

    def block(self, n):
        t = n.tag
        if t in ("h1", "h2", "h3", "h4", "h5", "h6"):
            text = self.inline(n.children).strip().replace("\n", " ")
            return f"{'#' * int(t[1])} {text}" if text else ""
        if t == "hr":
            return "---"
        if t == "pre":
            return "```\n" + text_of(n).strip("\n") + "\n```"
        if t == "blockquote":
            inner = self.blocks(n.children)
            return "\n".join(("> " + line).rstrip() if line else ">" for line in inner.split("\n"))
        if t in ("ul", "ol"):
            return self.list_(n)
        if t == "iframe":
            return self.iframe(n)
        if t == "table":
            return self.table(n)
        return self.blocks(n.children)

    def list_(self, n):
        items, i = [], 1
        for c in n.children:
            if not isinstance(c, Node):
                continue
            if c.tag != "li":
                if c.tag in ("ul", "ol") and items:  # stray nested list
                    items[-1] += "\n" + indent(self.list_(c), "    ")
                continue
            marker = f"{i}. " if n.tag == "ol" else "- "
            i += 1
            body = self.blocks(c.children)
            body = re.sub(r"\n{2,}", "\n", body)
            items.append(marker + indent(body, " " * len(marker)).lstrip())
        return "\n".join(items)

    def table(self, n):
        rows = [r for r in walk(n) if isinstance(r, Node) and r.tag == "tr"]
        cells = [[c for c in r.children if isinstance(c, Node) and c.tag in ("td", "th")] for r in rows]
        width = max((len(r) for r in cells), default=0)
        has_img = any(isinstance(x, Node) and x.tag == "img" for x in walk(n))
        if width <= 1 or has_img:  # layout table (e.g. Blogger image + caption)
            return "\n\n".join(b for r in cells for c in r if (b := self.blocks(c.children)))
        lines = []
        for k, r in enumerate(cells):
            vals = [self.inline(c.children).strip().replace("|", "\\|").replace("\n", " ") for c in r]
            vals += [""] * (width - len(vals))
            lines.append("| " + " | ".join(vals) + " |")
            if k == 0:
                lines.append("|" + "---|" * width)
        return "\n".join(lines)


def walk(n):
    for c in n.children:
        yield c
        if isinstance(c, Node):
            yield from walk(c)


def text_of(n):
    return "".join(c if isinstance(c, str) else ("\n" if c.tag == "br" else text_of(c)) for c in n.children)


def split_ws(s):
    m = re.match(r"^(\s*)(.*?)(\s*)$", s, re.S)
    return m.group(1), m.group(2), m.group(3)


def indent(s, pad):
    return "\n".join(pad + line if line else line for line in s.split("\n"))


def html_to_md(content, image_map):
    tb = TreeBuilder()
    tb.feed(content)
    tb.close()
    md = Converter(image_map).blocks(tb.root.children)
    md = re.sub(r"[ \t]+\n", lambda m: "  \n" if m.group(0).startswith("  ") else "\n", md)
    return re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"


# --------------------------------------------------------------------- images

def image_urls(content):
    tb = TreeBuilder()
    tb.feed(content)
    urls = []
    for n in walk(tb.root):
        if not isinstance(n, Node):
            continue
        if n.tag == "img" and n.attrs.get("src", "").startswith("http"):
            urls.append(n.attrs["src"])
        if n.tag == "a":
            href = n.attrs.get("href", "")
            host = urllib.parse.urlparse(href).netloc
            if host.endswith("googleusercontent.com") or host.endswith("bp.blogspot.com"):
                urls.append(href)  # Blogger's link to the full-size image
    return list(dict.fromkeys(urls))


def local_name(url, content_type):
    path = urllib.parse.unquote(urllib.parse.urlparse(url).path)
    stem, ext = os.path.splitext(os.path.basename(path))
    if not ext or len(ext) > 5:
        ext = mimetypes.guess_extension((content_type or "").split(";")[0].strip()) or ".img"
        stem = os.path.basename(path)
    stem = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")[:60] or "image"
    return f"{stem}-{hashlib.sha1(url.encode()).hexdigest()[:8]}{ext.lower()}"


def download_images(urls, dry_run):
    mapping = {}
    os.makedirs(IMAGES, exist_ok=True)
    for url in urls:
        if dry_run:
            continue
        try:
            data, ctype = get(url)
        except Exception as e:  # keep the remote URL if it cannot be fetched
            print(f"    ! image not fetched ({e}): {url}", file=sys.stderr)
            continue
        if not ctype.startswith("image/"):
            continue
        name = local_name(url, ctype)
        target = os.path.join(IMAGES, name)
        if not os.path.exists(target):
            with open(target, "wb") as f:
                f.write(data)
        mapping[url] = "../_images/" + name
    return mapping


# ----------------------------------------------------------------- archive I/O

def read_front_matter(path):
    meta = {}
    with open(path, encoding="utf-8") as f:
        if f.readline().strip() != "---":
            return meta
        for line in f:
            if line.strip() == "---":
                break
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    return meta


def archived_posts():
    """source url -> path of the existing file."""
    found = {}
    for theme in THEMES:
        d = os.path.join(HERE, theme)
        for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if name.endswith(".md") and name != "README.md":
                p = os.path.join(d, name)
                src = read_front_matter(p).get("source")
                if src:
                    found[src] = p
    return found


def pick_theme(title, labels):
    for theme, rx in TITLE_RULES:
        if re.search(rx, title, re.I):
            return theme
    for label in labels:
        if label in LABEL_RULES:
            return LABEL_RULES[label]
    return "general-and-reflections"


def write_post(entry, existing, force, dry_run):
    url = next(l["href"] for l in entry["link"] if l["rel"] == "alternate")
    if url in existing and not force:
        return None
    title = html.unescape(entry["title"]["$t"]).strip() or "(untitled)"
    date = entry["published"]["$t"][:10]
    updated = entry["updated"]["$t"][:10]
    labels = [c["term"] for c in entry.get("category", [])]
    content = entry.get("content", {}).get("$t", "")

    if url in existing:
        path = existing[url]
        theme = os.path.basename(os.path.dirname(path))
    else:
        theme = pick_theme(title, labels)
        slug = os.path.splitext(os.path.basename(urllib.parse.urlparse(url).path))[0]
        path = os.path.join(HERE, theme, f"{date}-{slug}.md")
    print(f"  {date}  {theme:32}  {title}")
    if dry_run:
        return path

    images = download_images(image_urls(content), dry_run)
    body = html_to_md(content, images)

    fm = ["---", f"title: {json.dumps(title, ensure_ascii=False)}", f"date: {date}"]
    if updated != date:
        fm.append(f"updated: {updated}")
    fm += [f"theme: {theme}", f"labels: [{', '.join(labels)}]", f"source: {url}", "---", ""]
    byline = f"*Published {date}" + (f", updated {updated}" if updated != date else "")
    if labels:
        byline += " · Labels: " + ", ".join(labels)
    head = [f"# {title}", "", byline + "*  ", f"*Source: <{url}>*", "", "---", ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(fm + head) + "\n" + body)
    return path


# -------------------------------------------------------------------- indexes

def heading(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("# "):
                return line[2:].rstrip("\n")
    return os.path.basename(path)


def write_indexes():
    all_posts, label_counts = [], {}
    theme_counts = {}
    for theme, name in THEMES.items():
        d = os.path.join(HERE, theme)
        index = os.path.join(d, "README.md")
        old_order = {}  # keep same-date posts in the order the index already has them
        if os.path.exists(index):
            with open(index, encoding="utf-8") as f:
                old_order = {m: i for i, m in enumerate(re.findall(r"\]\(\./([^)]+\.md)\)", f.read()))}
        posts = []
        for fn in os.listdir(d):
            if fn.endswith(".md") and fn != "README.md":
                m = read_front_matter(os.path.join(d, fn))
                labels = [x.strip() for x in m.get("labels", "[]").strip("[]").split(",") if x.strip()]
                posts.append((m.get("date", fn[:10]), fn, heading(os.path.join(d, fn)), labels))
                for lab in labels:
                    label_counts[lab] = label_counts.get(lab, 0) + 1
        posts.sort(key=lambda p: (p[0], old_order.get(p[1], len(old_order)), p[1]))
        theme_counts[theme] = len(posts)
        all_posts += posts
        lines = [f"# {name}", "",
                 f"{len(posts)} posts from *{BLOG_NAME}* ({posts[0][0]} – {posts[-1][0]}).", "",
                 "| Date | Post | Labels |", "|---|---|---|"]
        lines += [f"| {d_} | [{t.replace('|', '&#124;')}](./{fn}) | {', '.join(l)} |" for d_, fn, t, l in posts]
        with open(os.path.join(d, "README.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    readme = os.path.join(HERE, "README.md")
    with open(readme, encoding="utf-8") as f:
        text = f.read()
    dates = sorted(p[0] for p in all_posts)
    n_images = len([x for x in os.listdir(IMAGES) if not x.startswith(".")])
    today = dt.date.today().isoformat()
    text = re.sub(r"(\*\*Last ingested\*\* \| \*\*)[\d-]+", rf"\g<1>{today}", text)
    text = re.sub(r"(\*\*Posts\*\* \| )\d+", rf"\g<1>{len(all_posts)}", text)
    text = re.sub(r"(\*\*Date range\*\* \| )[\d-]+ → [\d-]+", rf"\g<1>{dates[0]} → {dates[-1]}", text)
    text = re.sub(r"(\*\*Images\*\* \| )\d+", rf"\g<1>{n_images}", text)
    text = re.sub(r"exist on only ~(\d+) of the \d+ posts",
                  lambda m: f"exist on only ~{m.group(1)} of the {len(all_posts)} posts", text)
    for theme, count in theme_counts.items():
        text = re.sub(rf"(\(\./{theme}/\) \| )\d+", rf"\g<1>{count}", text)
    for label, count in label_counts.items():
        text = re.sub(rf"(?m)^(- {re.escape(label)} — )\d+$", rf"\g<1>{count}", text)
    with open(readme, "w", encoding="utf-8") as f:
        f.write(text)


# ----------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="list new posts, write nothing")
    ap.add_argument("--force", action="store_true", help="re-fetch posts already archived")
    ap.add_argument("--index-only", action="store_true", help="only regenerate READMEs")
    args = ap.parse_args()

    if not args.index_only:
        entries = fetch_feed()
        existing = archived_posts()
        print(f"Feed has {len(entries)} posts; {len(existing)} already archived.")
        written = [p for e in entries if (p := write_post(e, existing, args.force, args.dry_run))]
        print(f"{'Would write' if args.dry_run else 'Wrote'} {len(written)} post(s).")
        if args.dry_run:
            return
    write_indexes()
    print("Indexes and README updated.")


if __name__ == "__main__":
    main()
