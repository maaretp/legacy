#!/usr/bin/env python3
"""Fetch all my published articles from dev.to/maaretp into this folder.

Uses the public dev.to API (no key needed for published articles):
  GET /api/articles?username=maaretp     -> list
  GET /api/articles/<id>                 -> body_markdown (the original Markdown)

For each article it writes `devto/YYYY-MM-DD-<slug>.md` with YAML front matter
(title, date, updated, tags, url, canonical_url, description) and the original
Markdown body. Images hosted by dev.to (and the cover image) are downloaded into
`devto/_images/` and the Markdown is pointed at them; the original URLs stay in
the files' history and in `url`. Everything is re-fetched every run (there are
few articles), so edits made on dev.to come through. Then `README.md` is
rebuilt as a chronological index.

Drafts and unlisted posts are not in the public API and are not fetched.

Usage:
  python3 fetch_articles.py             # fetch / refresh everything
  python3 fetch_articles.py --dry-run   # list articles only
  python3 fetch_articles.py --no-images # keep image URLs remote
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse

USER = "maaretp"
API = "https://dev.to/api"
HERE = os.path.dirname(os.path.abspath(__file__))
IMAGES = os.path.join(HERE, "_images")
UA = "Mozilla/5.0 (archive fetcher)"
IMAGE_HOST = re.compile(r"(^|\.)(dev\.to|res\.cloudinary\.com)$|^(dev-to-uploads|thepracticaldev)\.s3[.\w-]*\.amazonaws\.com$")


def get(url):
    """Fetch with curl (python.org builds on macOS often lack a CA bundle)."""
    for attempt in range(4):
        with tempfile.NamedTemporaryFile() as tmp:
            r = subprocess.run(["curl", "-sSL", "--max-time", "60", "-A", UA, "-o", tmp.name,
                                "-w", "%{http_code} %{content_type}", url],
                               capture_output=True, text=True)
            code, _, ctype = r.stdout.partition(" ")
            if r.returncode == 0 and code == "429":  # dev.to rate limit
                time.sleep(2 * (attempt + 1))
                continue
            if r.returncode or not code.startswith("2"):
                raise RuntimeError(f"HTTP {code or '?'} {r.stderr.strip()}".strip())
            return open(tmp.name, "rb").read(), ctype
    raise RuntimeError("rate limited")


def list_articles():
    out, page = [], 1
    while True:
        batch = json.loads(get(f"{API}/articles?username={USER}&per_page=1000&page={page}")[0])
        out += batch
        if len(batch) < 1000:
            return out
        page += 1


def image_url(u):
    """dev.to wraps images in a resizing proxy; unwrap to the original."""
    m = re.match(r"https://media\d?\.dev\.to/.*?/(https?%3A%2F%2F.+|https?://.+)$", u)
    return urllib.parse.unquote(m.group(1)) if m else u


def local_image(url):
    src = image_url(url)
    path = urllib.parse.unquote(urllib.parse.urlparse(src).path)
    stem, ext = os.path.splitext(os.path.basename(path))
    stem = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")[:60] or "image"
    name = f"{stem}-{hashlib.sha1(src.encode()).hexdigest()[:8]}"
    existing = [f for f in os.listdir(IMAGES) if f.startswith(name + ".")]
    if existing:
        return existing[0]
    data, ctype = get(src)
    if not ctype.startswith("image/"):
        raise RuntimeError(f"not an image ({ctype})")
    if not ext or len(ext) > 5:
        ext = "." + ctype.split("/")[1].split(";")[0].replace("jpeg", "jpg").replace("svg+xml", "svg")
    name += ext.lower()
    with open(os.path.join(IMAGES, name), "wb") as f:
        f.write(data)
    return name


def localise_images(md, cover):
    os.makedirs(IMAGES, exist_ok=True)
    urls = re.findall(r"https?://[^\s)\"'<>]+", md)
    urls = [u for u in dict.fromkeys(urls) if IMAGE_HOST.search(urllib.parse.urlparse(u).netloc)]
    cover_local = None
    for u in urls + ([cover] if cover else []):
        try:
            name = local_image(u)
        except Exception as e:
            print(f"    ! image not fetched ({e}): {u}", file=sys.stderr)
            continue
        if u == cover:
            cover_local = f"./_images/{name}"
        else:
            md = md.replace(u, f"./_images/{name}")
    return md, cover_local


def yaml_str(s):
    return json.dumps(s or "", ensure_ascii=False)


def write_article(summary, images):
    art = json.loads(get(f"{API}/articles/{summary['id']}")[0])
    date = art["published_at"][:10]
    updated = (art.get("edited_at") or "")[:10]
    slug = re.sub(r"-[a-z0-9]{3,4}$", "", art["slug"])
    path = os.path.join(HERE, f"{date}-{slug}.md")
    body = art["body_markdown"].replace("\r\n", "\n")
    # body_markdown may carry dev.to's own front matter (title/tags/etc.) - drop it
    body = re.sub(r"\A---\n.*?\n---\n", "", body, flags=re.S).strip() + "\n"
    cover = art.get("cover_image")
    cover_local = None
    if images:
        body, cover_local = localise_images(body, cover)

    tags = art.get("tags") or art.get("tag_list") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]
    fm = ["---", f"title: {yaml_str(art['title'])}", f"date: {date}"]
    if updated and updated != date:
        fm.append(f"updated: {updated}")
    fm += [f"tags: [{', '.join(tags)}]", f"url: {art['url']}"]
    if art.get("canonical_url") and art["canonical_url"] != art["url"]:
        fm.append(f"canonical_url: {art['canonical_url']}")
    if art.get("description"):
        fm.append(f"description: {yaml_str(art['description'])}")
    if cover:
        fm.append(f"cover_image: {cover_local or cover}")
    fm += ["---", ""]
    head = [f"# {art['title']}", "",
            f"*Published on dev.to {date}" + (f", updated {updated}" if updated and updated != date else "") + "*  ",
            f"*Source: <{art['url']}>*", ""]
    if cover:
        head += [f"![Cover image]({cover_local or cover})", ""]
    head += ["---", ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(fm + head) + "\n" + body)
    return date, os.path.basename(path), art["title"], tags


def write_index(rows):
    rows.sort()
    lines = ["# dev.to articles", "",
             f"A local archive of my articles on [dev.to/{USER}](https://dev.to/{USER}), "
             f"fetched with [`fetch_articles.py`](./fetch_articles.py).", "",
             f"**Last fetched:** {dt.date.today().isoformat()} · **Articles:** {len(rows)}", "",
             "| Date | Article | Tags |", "|---|---|---|"]
    lines += [f"| {d} | [{t.replace('|', '&#124;')}](./{fn}) | {', '.join(tags)} |" for d, fn, t, tags in rows]
    with open(os.path.join(HERE, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-images", action="store_true")
    args = ap.parse_args()

    articles = list_articles()
    print(f"{len(articles)} published article(s) on dev.to/{USER}")
    if args.dry_run:
        for a in sorted(articles, key=lambda a: a["published_at"]):
            print(f"  {a['published_at'][:10]}  {a['title']}")
        return
    rows = []
    for a in articles:
        print(f"  {a['published_at'][:10]}  {a['title']}")
        rows.append(write_article(a, not args.no_images))
        time.sleep(0.5)  # be gentle with the API
    write_index(rows)
    print("Wrote articles and README.md")


if __name__ == "__main__":
    main()
