---
title: "Blogging behind calendar doors"
date: 2026-12-18
theme: general-and-reflections
labels: []
source: https://visible-quality.blogspot.com/2026/12/blogging-behind-calendar-doors.html
---

# Blogging behind calendar doors

*Published 2026-12-18*  
*Source: <https://visible-quality.blogspot.com/2026/12/blogging-behind-calendar-doors.html>*

---

*As Maaret is working hands-free due to a broken bone, she resorted to writing this blog post AI-assisted, unlike the other ones, where she is, well, or has been, adamant on self-writing everything.*

It's been quiet here in December. Not because I stopped writing. I have been writing pretty much every day, just somewhere else: behind the doors of an advent calendar. Our quality engineering team at CGI in Finland made one, the [Xmas QE-lendar](https://qe-at-cgi-fi.github.io/xmas-qe-lendar). It has 24 doors for December, then a gap, and one more door for the first of January.

![The Xmas QE-lendar on 18 December: 24 gift-wrapped doors in shuffled order, the opened ones with golden bows, and one more door waiting for the new year](../_images/thumbnail-c10eac78.png)

I'm going to write about all of it in one go. What I'm not going to do is tell you which doors are already open. As I write this, some are, and the rest are written, translated and waiting for their midnight. If you want to know which idea is behind which door, you'll have to work for it, and compare what you can see in the calendar with what you read here. Which, if you think about it, is a testing exercise.

The calendar has a tagline that closes every door: *fully automated, deeply human*. It turned out to be a useful way to sort the doors too. Some were about the calendar itself, built and tested while it was being built. The rest split into the fully automated and the deeply human.

## The calendar as the system under test

The calendar is a small single-page app. Doors unlock at midnight Finnish time, wherever the viewer is. Unreleased content lives in a private repository until a pipeline releases it every evening before midnight. That is not a lot of software. It is enough software to test.

So instead of making up examples, we made the calendar the example. Every time we added something to it, we tested it, and wrote a door about how. The calendar was being built in public, while people were already using it, and it showed.

**Time and secrets.** Something that has to happen at midnight is best done unattended, with the human in the loop asleep. But a tester who looks under the surface finds that a door released before midnight is already in the page's code, and that the lock trusts the clock of the viewer's own computer. And scheduled pipelines run in UTC, and the documentation says they can be delayed when the platform is busy. What we learned is that they are not delayed only when the platform is busy. They are always delayed, by anything up to almost a full day, but never by less than about 9 hours. A backup run fifteen minutes after the first one does not help much with that. What does hold is the rule that nothing gets released too early.

**Testing the tests.** At one point we had 28 green tests and a tree that was a watermelon: green on the outside, red on the inside. Mutation testing is a technique decades old that for most of us stayed in books and conference talks. We just asked for it. With AI, the threshold to a technique you've been meaning to try is the length of a sentence. It took us to almost 200 tests, one real bug and a handful of gaps closed.

**Rules instead of examples.** Property-based testing against the hosted calendar, with properties like "a locked door never shows what is inside". It found a new bug in seconds: open the calendar in two tabs, and a door you opened in one can be forgotten by the other. None of our tests looked at two tabs at once. People do.

**Accessibility, localization and performance.** An accessibility audit that ran on every commit in every language. A results table that got said in words for screen readers. Translations drafted with AI, which taught us that a perfect fallback is also a perfect hiding place for a missing translation. A polite load test of the midnight rush, where the first lesson was that the machine making the load is part of the system you test, and the biggest finding was in the bytes of our own pictures, not in the hosting.

**The pipeline and the hidden things.** A pre-commit hook so tests run because we commit, not because someone remembers. A pipeline that knows what it costs, with the expensive kinds of testing automated but not run on every commit. Easter eggs that are hidden but not untested. And a calendar with no analytics, no cookies and no third-party scripts, so we honestly do not know how many people opened today's door.

That last one is my favourite thing about the whole build. The calendar collects nothing, and we still knew enough to write about it every day.

If you read my previous post, this will sound familiar. Testing what I produced while I was producing it did not slow anything down. Every new kind of testing found something, and every fix made the next door easier to write. The calendar's commit history is the most honest description of what that looked like.

## Fully automated

The rest of the doors were not about the calendar, even if the calendar shows up in them as an example. Some of them were clearly about automation.

- **Manual automation is not automation.** We count tests and coverage. The better question is whether you can get on with other work while the automation runs, or whether you are still the one who starts it, watches it and reads the results.
- **Testing in production.** Caring about your feature in production, not just up to it. Funnels counted before the night and compared after it, feature toggles that keep a present wrapped (and ten of them make 1,024 possible Christmases), and asking agents to show the change early when they write so much of our code.
- **Automation as a strategy that runs.** A view from a leadership table, where a testing strategy built fully on automation, and actually carried out, turned an expected 10,000 tickets a year into 400.
- **Test cases as an output.** Generate test cases from specifications, and you give the execution something to hallucinate on. Generate them from what you actually see, then reconcile back to the specifications, and the disagreements are what testing is for.
- **Framework arguments.** Underneath the style debates, we want two things: when a test fails, to know where and why, and when we fix it, one change in one place. Writing a framework is the easy part. Writing one a whole team shares is not.
- **Regulation of AI.** The EU AI Act sorts AI by risk, in a pyramid that anyone who knows the test pyramid will recognise. A law can demand, but only checking tells whether the demand is met.

## Deeply human

And then there were the doors about being a person who tests, and a person who learns.

- **Repetition as tradition.** A test with a 60-year track record, and what we mean when we say testing is about doing the same checks again and again.
- **Accessibility as a right**, not a checklist.
- **Illusions.** Testers don't break the code, they break your illusions about the code. Some illusions are about intent, scope and risk. Others are about the organization around the code.
- **The lines between us.** When AI becomes an actor in a team, it takes some of the lines between people, and what used to happen between people no longer happens on its own.
- **Hats.** Seventeen kinds of work people in quality engineering end up doing. No role wears them all, and the T shape was never quite enough. Most of us are a comb with missing teeth.
- **Headlights.** Testing as the headlights of the project, and testing as mental health work, because not knowing is heavier than knowing something bad.
- **Spotting and naming bugs**, and how even professional testers could use practice in both.
- **The tester you didn't see coming.** A report that lists testers among the fastest-declining roles, and the same report listing the skills employers need most, which read like a description of exploratory testing.
- **Agency.** Don't give me a task, give me a problem or a goal and the boundaries. Agents can take actions, but agency stays human.
- **Privacy** as rights that can be tested as features, all the way to the backups, the logs and the copy of production in the test environment.
- **A second brain.** Note-taking as the ingest, the testing story as what you generate from it.

## The second brain that started quoting me

That second brain door is the one I want to tell a story about.

This autumn I built a second brain of my own, from all the things I have written in public over the years. 43,330 things since November 2009 on Twitter, Mastodon and LinkedIn, and some 950 blog posts on top. None of it was written for a second brain. It was written to think. For the door, I introduced it into the calendar work as a sample of what a second brain can do.

What I did not expect or plan for was what happened next. Once my second brain was part of what the AI and I were working with, I became a source. For the next couple of days, the doors had me in them. My definitions, my lines from years ago, my words from this year, quoted back with the year they were written. Accurate quotes, nicely placed, and not at all what I had meant to happen. The door that introduced the second brain even had one of my old notes in it, about being quoted for the fourth time on something I keep rotating back to.

It went on until we got to a topic where I said: I don't want to be quoted on this one. After that, I wasn't.

This is the funny part of introducing new things into work with AI at a later stage. You add a source for one purpose, and it does not stay in that purpose. It becomes part of everything that comes after. It's a change like any other change, and it had effects I didn't design for. I noticed them the way you notice most things: by reading what came out, and asking whether it was what I wanted. It was a little bit flattering, and a little bit not what a team calendar is for.

The door about agency has a definition I like: your choices are yours to make, and you don't need to choose right, because you get to choose again. Turns out that applies to being quoted, too.

## Describing experiences in hindsight, with AI

The calendar is not the only place where I've let AI describe my work after the fact.

The work is done by me. The description, written by AI from what the work left behind, is sometimes more honest than mine. When it reports on the time I used, it knows in more detail than I do, because it reads it from the commits and the logs, not from my memory. And my memory tends to discount things, especially around what I want to emphasize. I remember the story I want to tell. The history remembers what happened.

I've now done four experience report style presentations for our community of practice at work, on project work I did for testing. All of them improv: a report generated from the work, slides generated from the report, and me talking through them without rehearsing. The preparation was the work itself. The slides were an artifact of it.

So I decided that at least this once, I would allow AI to write a post by me too. This is that post. The calendar, the testing and the choices behind both are mine. The words describing them are this time more of a pair effort than I usually allow on this blog.

## Go open the doors

A door a day turned out to be a rhythm I could keep, with AI to pair with and a team to review and translate. It also turned out to be a lot of writing that didn't happen here.

So if you missed this blog in December, the writing is in the calendar. Some of it you can read today. Some of it opens at midnight. And one door is still waiting for the new year.
