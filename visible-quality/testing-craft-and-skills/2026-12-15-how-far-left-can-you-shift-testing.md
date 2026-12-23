---
title: "How far left can you shift - testing before the RFP goes out"
date: 2026-12-15
theme: testing-craft-and-skills
labels: []
source: https://visible-quality.blogspot.com/2026/12/how-far-left-can-you-shift-testing.html
---

# How far left can you shift - testing before the RFP goes out

*Published 2026-12-15*  
*Source: <https://visible-quality.blogspot.com/2026/12/how-far-left-can-you-shift-testing.html>*

---

I just wrapped up an assignment that I want to write about in enough detail that someone else could follow the method. I can't tell you anything about the client or what they are buying, so I won't. What I can tell you is how I worked, what came out of it, and what I had to relearn about testing the stuff I was producing while I was producing it.

Anne-Marie Charrett has a way of putting shift left that has stuck with me:

> The ultimate shift left is onboarding a new person into a project, or into an organization.

When you're bringing in contractors with a mix of different kinds of experiences, testing often gets to join a little later. The contract is signed, the vendor is chosen, and then someone asks about testing. This time, testing got to join before the RFP ever went out. There was no vendor yet, no code, not even a signed contract. Just text that will decide what gets built, how it gets priced, and who tests what.

The assignment was to review those bidding materials from a testing perspective before they get published to vendors. Two parallel procurements with partly shared attachments, around 78 files per version: Word documents, Excel requirement forms with scoring formulas, contract drafts, PDFs. A time-box of 37.5 hours with checkpoints on days 1, 3 and 5. I was there to answer two questions:

1. What are the risks for *ordering*? Will the bids be comparable, does the requirement text allow creative interpretation, and does the price quietly move to change management?
2. What are the risks for *testing the delivery*? Who is responsible for what in acceptance testing, and what are the criteria, environments, data, integrations and schedule?

## What I brought in before the first document

An LLM wiki is a container. It gets useful from what you put into it, and the first sources I added were not the bidding materials. They were mine.

**A vision of an RFP worth answering.** I wrote down what an RFP could look like if it was designed with both the client and the vendor in mind. The best vendors would *want* to answer it, it would show their real differences, and the prices would stay comparable *after* the contract is signed. The last one is the one I care about. Comparing prices at bidding time does not mean much if the real price gets made in change management, where there is no competition anymore.

The root cause I keep coming back to is this:

> Scope does not creep, understanding grows.

A requirement is always a compression, and different vendors decompress the same sentence into different amounts of work. Take a made-up requirement like "the system supports importing data from the old system":

- **A:** a one-time file import. Days.
- **B:** a repeatable import with validation. Weeks.
- **C:** what the client actually needs, with scheduled imports, reconciliation, error handling and an audit trail. Months.

Bid A wins on price, C is what is needed, and the difference gets billed as changes. You can't make understanding stop growing. What an RFP can do is make the price of that growth predictable and part of the competition.

From the vision, I collected a handful of design principles to review against. Separate the common floor (short, verifiable, yes/no) from the space for differentiation (open, evidence-based, scored). Describe needs as example scenarios that double as acceptance tests. Price the growth of understanding into the comparison. Differentiate with evidence rather than promises. And make responding enjoyable, because that decides who bothers to respond at all: short, consistent, no contradictions, scoring visible up front, a real Q&A round, and the cost of bidding in proportion to the chance of winning.

**The constraints of this kind of procurement.** I had the LLM research the principles and rules of public procurement: equal treatment, transparency, proportionality, and the rule that a substantial change to a signed contract may require a new competition. That last one turned change management from a commercial question into a legal one, and explained why the mechanisms in my vision were more than nice to have. Later on, the client added a constraint of their own that shaped a lot of what came after: you don't ask bidders for information you won't use in the comparison.

**Review rules from experience.** From test-driven documentation work I know that a few well-chosen review rules find most of the important problems. I used five:

- **S1 Interpretation:** could two competent vendors read this as different amounts of work? → it needs an example.
- **S2 Differentiation:** does this tell vendors apart, or will everyone answer the same? → remove it or turn it into evidence.
- **S3 Price of change:** if this changes during delivery, do we already know how the change is priced?
- **S4 Delivery and acceptance:** do we know at ordering time in which delivery this gets done and by which criteria it is accepted?
- **S5 Verifiability:** how, by whom, and with what data is this verified in acceptance?

Something the LLM and I learned together early on: the strongest interpretation gaps are not in vague words. They are in what the requirement *leaves unsaid* \- which data, from where, for how long, and who does it. A word-list heuristic didn't find those. Reading did.

## The wiki that holds it all

I built this on the *LLM wiki* idea. Instead of asking an LLM about the documents again and again and having it rediscover things from scratch every time, the LLM builds and maintains a wiki of markdown files that sits between me and the sources. Every source I add and every question I ask gets compiled into the wiki and stays there.

I don't do this in a chat window. I use a coding harness: this time Codex and some GitHub Copilot, and a lot of times also Claude Code. Pretty much any of them works, as long as it can deal with a lot more than the 40 or so files you get as a limit in something like ChatGPT. With 78 files per version and nine versions, that limit would have ended the method before it started.

If you do this, make sure the AI tools you use are contractually protected to whatever level your client needs. Bidding materials before publishing are not something you paste into whatever tool happens to be open. How to set all of that up is a long story, for another time.

The method only says that we are writing a wiki. It does not say what goes into it. The transformations are driven by me, not by the method. I choose what goes into the wiki, which aspects we dig out and in what order, and how they map together into the storyline I want to build. And I don't build that storyline for the sake of the storyline. I build it so that I can regenerate things whenever changes happen. That turned out to matter a lot more than I expected, as you'll see from the nine versions.

![The setup: raw sources, text and snapshots, the wiki and the outputs, with the schema guiding the LLM](../_images/thumbnail-af482493.png)

There are three layers:

- **Raw sources** that I bring in and nobody edits. My own notes, the vision and the procurement constraints sit here next to the bidding materials. Every version gets archived.
- **The wiki** that the LLM writes: a page per source, topic pages, risk registers, questions, syntheses and generated views. About 110 pages by the end.
- **The schema**, an AGENTS.md file that the LLM reads every session. It says what the wiki is for, how pages are structured, what every risk must contain, and which workflows exist. We wrote it together, and it changed as I made decisions. When I settled on a term or a principle, it went into the schema, and from then on it held across sessions.

Four workflows did the work: *ingest* a source, take in a *new version*, answer a *question* (and file the good answers back as pages), and *lint* the wiki for contradictions, broken links and stale claims. Every action gets a line in an append-only log, and everything is in git. Small scripts did the boring parts: converting binaries to text, snapshotting each version with checksums, diffing versions file by file, checking Excel formulas at cell level and generating views. The checkpoint decks were generated from the wiki too, so the numbers on the slides came from the same place as the analysis.

## Inside the wiki - risks, misuse scenarios and three horizons

![How a finding travels: from what I brought in, through review rules, to a risk, a misuse scenario, and feedback on three horizons](../_images/thumbnail-c2bf7b22.png)

**Risks with a fixed shape.** Every risk has the same parts: the observation with a quote and a reference to the exact paragraph, why it is a risk, an example with interpretations A/B/C where possible, and feedback. The LLM marks its own reasoning as *interpretation* or *hypothesis*, separate from what the document says. That separation is what allowed me to read fast and use my judgment where it was needed. The two procurements got separate registers, with the same number meaning the counterpart risk on the other side. Every risk is also tagged by what it endangers: ordering, testing the delivery, or just the quality of the document. We ended up with 81 risks, and since they all had the same shape, scripts could count them, check them and build views of them.

**Problems in the documents, separately.** Not everything is a risk to the client's goals. Contradictions between attachments, references to the wrong section, a scoring formula that doesn't add up to its stated maximum, draft comments left in. Those still matter, because when attachments contradict each other, a vendor gets to pick the cheaper reading. They went into the fix lists with their own priority.

**Misuse scenarios.** This is the part I enjoyed the most. For every gap, I had the LLM write it from the vendor's side. How could a bidder answer *to the letter* of the text, look better in the comparison, and move the cost to the client after signing? We ended up with 26 tactics and about 50 concrete scenarios across the two procurements, each with quotes from the actual text, how to detect it in a bid, and what would block it. The tactics got names like:

- *Yes, but separately:* answer yes to everything, deliver it "as a separately agreed whole".
- *Minimal assistance:* "assisting in acceptance testing" priced as answering a few questions.
- *Cheapest reading:* when attachments contradict, choose the cheapest one.
- *Reclassify the defect:* what acceptance testing finds is "minor", a "change request" or an "extension".
- *Own load profile:* the vendor picks the "key paths" and "normal load" for performance testing.
- *Acceptance testing as the vendor's testing:* unlimited rounds, and the client's effort costs the vendor nothing.
- *Accepted without acceptance:* silence after a deadline counts as acceptance.

The scenarios make no claims about any vendor's intentions. Most of the time a bidder ends up here in good faith, because the RFP rewards the minimal interpretation. A vendor who prices uncertainty honestly loses to one who leaves it unpriced and bills it later as changes. The problem is in the structure, not in the people. As a tester, I see each scenario as an attack on the RFP and each fix as its defense. That made them tests, and I'll come back to that.

On top of the scenarios, a few *incentive themes* described the dynamics that drive several risks at once: underpricing and repricing later, acceptance fatigue as the go-live date gets closer, whose fault the delay is, lock-in, how realistic the schedule is, and what the vendor needs from the client to succeed at all.

**Two counting exercises for the acceptance tester.** The LLM classified every requirement row by how directly an acceptance test could be written from it: straightforward, inferable from elsewhere, has gaps, significantly unclear, or not testable at all (like a liability clause). Roughly 35-43% were straightforward, and about one in five had gaps that would turn into acceptance disputes. It also pulled out every obligating sentence from the other attachments, a bit over 650 per procurement, and classified how each would be verified: tested by the client, inspected as a vendor deliverable, visible through reporting over the contract period, or a task the client has to resource itself. That gives a rough size for acceptance testing before anyone has written a test plan.

### Three horizons

The structural decision that helped the most was writing feedback for every risk on three horizons. A risk that isn't fixed doesn't go away. It moves.

1. **H1 Immediate fixes.** What to change in the RFP or contract *before publishing*, written as current text → proposed text, with a priority. P1 must fix (appeal risk, a contradiction that blocks comparable answers, a price that escapes the comparison, an acceptance condition you can't agree on afterwards), P2 recommended (could also go out as a Q&A clarification), P3 tidying.
2. **H2 Test planning.** What to address in test planning while bids come in and the project gets started: what to check in each bid's project plan and testing approach, what to clarify to all bidders, and what to pin down with the winner before signing, since the winning project plan becomes binding. All within the procurement rules, which meant not asking bidders for descriptions nobody would score.
3. **H3 Acceptance testing.** What whoever runs acceptance testing needs to know: roles, criteria, environments, data, effort, and the moments where the misuse tactics show up for real during delivery.

Feedback was written in one place only, under the risk, and the per-horizon lists were generated from there. When the client made a decision, for example that *the vendor verifies, the client accepts*, it went into the schema and rewrote close to 90 H3 lines in both registers in one pass.

The horizons also made it easier for the client to say no to a fix. Not fixing something in H1 was a legitimate choice, as long as we knew where it went instead.

### Who tests is a sizing decision

The counting exercises gave me something I had not planned for: a size for the client's acceptance testing. Twice.

![Who does the testing changes the size of the client's acceptance testing: the later estimate is about a third of the first](../_images/thumbnail-9f8fb73a.jpg)

The first estimate assumed what the early text implied, that the client tests every obligation itself. Count the obligations, put a few test cases on each, add room for retesting, and fit it into the acceptance window.

Then the principle changed to *the vendor verifies, the client accepts*. The vendor proves every requirement with traceable evidence. The client tests the business scenarios and the end-to-end flows to its own systems, re-runs a sample of the vendor's evidence, reviews plans and reports, and decides. That came to about a third of the first estimate. And the work did not only shrink, it changed. It needs judgment more than headcount.

Who is responsible for which testing reads like a sentence or two in the contract. It sits there quietly until acceptance starts. Depending on which responsibilities the vendor carries in their offer, it can be a factor of three in the people the client has to free up from their day jobs. If the vendor's offer leaves them only "assisting" in acceptance testing, the client's need slides back towards the first estimate.

> Early agreements on responsibilities show up as work in acceptance. Plan for it early.

There was a twist that kept this out of the H1 fixes. If you write the full scope of testing into the RFP, a risk-aware vendor prices it in. Steering the vendor early in the specification phase gets the same result without that premium: test plan, responsibilities and traceability as conditions for accepting the specification. So this went to H3 as the first thing the test manager should do, not as more contract text.

## The results

![159 commits over 23 days, with nine versions of the material arriving](../_images/thumbnail-9347cad3.png)

The plan was a five-day review of one version. Reality was nine versions. The client's project team kept improving the materials while I was reviewing them: eight updates, sometimes two in one day. Across the comparisons, 133 attachments changed.

I did read most of the material. I could not have read nine versions of it. Not with changes as extensive as these, and not within 37.5 hours. What I could do was have each new version converted, snapshotted and diffed against the previous one, have the risks re-checked against the new text, and then read the changes and what the wiki flagged as resolved, partially resolved or newly broken. That is what it takes to review a moving target rather than a draft.

![From nine versions to 23 things still worth fixing](../_images/thumbnail-2a246179.jpg)

The work turned into:

- **81 risks**, kept separately for the two procurements.
- **291 fix proposals** (H1) as *current text → proposed text*, grouped into 16 themes and also listed document by document for whoever does the editing.
- After the client's own policy decisions in a workshop, a **minimum list of 12 items** (82 proposals) without which publishing would not be justified.
- In the final version, **23 items** left open, each with a note on where it moves if it isn't fixed: Q&A, contract, or the winning vendor's project plan.

The fixes themselves are the client's work, and that is how it should be. My part was turning observations into wordings they could take or leave. They took a lot, and chose differently on some, which then got recorded as their decisions rather than open risks.

And the time was 37.5 hours, which was what the assignment had. 27 of those in the first week, then a few hours per new version.

## Testing made it faster, not slower

Early on, I made a conscious choice not to test the materials I was producing. Testing makes things slower, I told myself, let's get the content out first.

I was wrong.

When I got to the H2 checklist, I tested it. I had the LLM write a fictional bid for each procurement with misuse tactics planted in it: 18 for one, 24 for the other, plus two decoys that looked suspicious but were fine. Then the checklist was run against the fictional bid, with and without the answers that the Q&A phase would give.

![Testing the bid evaluation checklist with planted tactics in a fictional bid](../_images/thumbnail-228db66e.png)

Without Q&A answers, the checklist caught about two thirds clearly and missed 3-4. With Q&A answers, almost everything. No false alarms on the decoys. More useful than the scores were the misses. Each of them pointed to a missing or vague line in the checklist, and the fixes went straight in. The second test also showed that fixes from the first one had not carried over to the other procurement's checklist. Nobody would have noticed that by reading.

There is a limitation. The same system that wrote the checklist wrote the test, so this is not a blind test. I recommended a blind run with one of the client's evaluators.

The misuse scenarios were the other test suite. Every time a new version arrived, they were re-run as regression tests against the new text: which tactics still work, which were partially blocked, which quoted sentences no longer exist. Turns out that was the fastest way to tell the client what a new version changed in terms of risk, rather than in terms of words. Through all nine versions, many tactics got harder, and none of them got fully blocked.

So in my humble opinion, well, not so humble opinion, testing did not delay getting things ready. It was closer to the opposite. It found what I needed to fix while fixing was still cheap, and it gave me something to re-run when the target moved. I knew this about software. Apparently I needed to relearn it for documents.

## What was left for the test manager

H3 turned into nine pages for whoever becomes the test manager when acceptance testing starts and the selected vendor needs steering. Tailored to this context:

- the situation as of the final version, in one page
- the principle *the vendor verifies, the client accepts*, and what it means in practice
- what the contract actually says about testing, collected in one place
- ten traps to watch for
- the first 30 days, week by week
- a checklist by phase, from specification to acceptance to support

Time will tell if those materials are useful. But I know I would have been happy if someone had given me a few pages of advice tailored to the context at hand when I started in a role like that. It would have let me start faster, and start from the risks someone already saw coming rather than discovering them all myself.

The wiki itself got cleaned up at the end to describe the final version only, with history left in git, so it can be a starting point for the next analysis instead of an archive of this one.

## The slides were an artifact of the work

When I described the project and the method to my colleagues at work, I got to try one more thing. I generated a report out of the work I had been doing with AI, with all the details, all the metrics and everything I had learned throughout the whole thing. Then I generated the slides from it, and delivered them in a 30-minute talk, pretty much on improv.

I didn't read the slides in advance. Well, I did the work in advance. And the slides were an artifact of the work.

That is the same idea as the storyline in the wiki. If the work is captured in a form you can regenerate from, the report, the slides and the talk are not separate pieces of work you need to prepare. They are views to what you already know.

159 commits, 37.5 hours, nine versions. I read most of it. The wiki read all of it. And testing what I produced was what made it fast enough to keep up.
