# Testing a story

Cheapest first. A test that needs a person or a fresh reader is *not run* until one has done it. Don't score it from the page.

## 1. The count

`python3 story_check.py story.json`. Fix the errors.

## 2. The blind test

**First**, take the beats that must land from the brief. For each, write what a viewer has to get, and whether pictures, words or both carry
it. Moving a beat to the words after a reader has missed it is a change to the story, so write it down as one.

The reader must not have seen the brief, script, title, key or this conversation. A person is best. An AI agent works if it starts fresh with
only the test sheet. Never give one the whole project: the answers are in it.

**Pictures only.** The key frames in order, numbered, with no captions and with file names that say nothing.

> These are frames from a video, in order. For each: who is there, what are they doing, what has changed since the last
> one? Say "unclear" where you can't tell. Then tell me what happened, in five sentences. What did you have to guess?

**Words only.** To a different reader, the text from `--words`. Ask what happened, who was speaking, and what they had to guess.

Ask about anything in particular only after that, and don't let the question give away that there is a hero, a wish or a loss.

**Marking.** Keep the first answer word for word. For each key frame, mark *got it*, *partly* or *missed*, for what can be *seen* apart from what
was meant to be *understood*. For each miss, choose one:

- **Fix it**, then show a **new** reader.
- **The words carry it.** Check that the words-only reader got it.
- **It needs motion or sound.** It becomes an open question for step 6.
- **It is meant to be unclear.** Only if the brief said so beforehand.

## 3. The score

Someone other than the writer, if possible. For each rule: **2** it works, **1** partly, or it had to be guessed, **0** missing, or it says the
opposite. *Not run* and *n/a* are different things. Quote the line or shot, or the score doesn't count.

- **The fault matters more than the number.** Name the exact join, line or shot, and write the replacement. Where scorers disagree, keep both.
- Report it as "19 of 24, 2 not run". Don't compare totals between videos.
- Fix the three weakest scenes first, with before and after text.
- Tell an AI scorer to look for faults, and don't say who wrote it. Doubt a high score.

**Gates** are S3, S4, P1, T1 and the viewers. Each is **pass**, **revise** (it scored 0, or 1 that nobody has accepted) or **pending** (untested, or
changed since). Only S4 can be **excluded**, with a reason, when nothing is lost.

## 4. Viewers

| | Short route | Full route |
|---|---|---|
| At the board | nobody extra | one or two people, to find faults |
| On the final cut | **1** new person | **3** new people, one at a time |

The page plays the cut and takes the answers. Put the question that matters most in `ask`: it appears only after they have told the story
back. In an explainer, make it a new case. Ask how something works, not for a one-word answer.

**Save each reply** whole, in `replies/`, as a UTF-8 `.txt` file named with a code you give that person: `P1.txt`. If they answer again,
`P1-2.txt`. Keep a private note of who each code is, and the message it came in. `story_check.py` reads the answers, and tells you which replies
it left out and why. A reply counts when it is:

- about **this cut**: the same pictures, times, words and sound, with every shot drawn. There is no separate "board" or "final" label. If nothing
  has changed since, a board viewer saw the final cut
- from someone **new**: not the owner, not anyone helping, and their first viewing. Two codes for one person is a mistake only you can catch
- **whole**: the retelling, an answer to `ask`, and the END line. "I couldn't follow it" is an answer
- played **the way people will get it** (`delivery`). Watching muted never counts for a cut that needs its sound. `both` needs someone for each, so at least two, even on the short route

**If you change `ask`,** nobody has to be replaced. Send the same people the page again, and save what comes back as `P1-2.txt`. The
exception: if the old question gave part of the answer away, ask new people.

**Reading them.** Report counts: "two of three missed the bowl". Look into every miss. Fix anything two people miss, and anything even one person
got wrong about a fact, safety or what a product does. "I'm lost" and "I'm bored" are shots to look at first. Three people find faults.
They can't tell you how an audience will feel.

## 5. The lock

Show the owner the final cut, the gates and what is still weak. If they say yes, add it to `story.json`:

```json
"lock": {"revision": "a1b2c3d4", "cut": "e5f6a7b8", "by": "who", "date": "2026-01-31", "words": "exactly what they said",
         "gates": {"S3": "pass", "S4": "excluded: nothing is lost", "P1": "pass", "T1": "pass", "viewers": "pass"}}
```

`story_check.py` prints both names, and refuses a lock with a gap in it. It can't tell whether the owner really said it, so never fill in `words`
for them. An untested draft that will never be shown stays provisional, and that is fine.

After any change the lock is off. Recheck what the change touches: the line, its shot, time and source, and any beat that relied on it. If the cut
changed, show new people. If only `ask` changed, the same people can answer it. Then ask the owner again.

## After release

A dip in the retention graph shows where people left, not why. Read it beside the comments. Bring what you learn back to `rules.md`, with the video
named, and remove rules that never catch anything.
