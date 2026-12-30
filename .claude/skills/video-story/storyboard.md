# From script to board

A board answers three questions for each moment: what do we see, from where, and what changes. Draw it rough.
Boxes, stick figures and flat colour are enough to test a story, and nobody minds throwing them away.

## Choosing shots

Go through the script once for each question.

1. **What must the viewer notice?** Write it for each beat in five words. That is the shot. If you need "and",
   it may be two shots, or a muddled beat. Keep it as one shot when the unbroken movement is the proof: a hand turning a
   device over shows it is one device, and a cut would lose that.
2. **Whose moment is it?** Put the camera with them: at their height, seeing what they see.
3. **How close?** Wide for where and how alone. Medium for what people do to each other. Close for a change of
   mind. Save the closest shot for the most important one.
4. **What should rhyme?** Repeat a framing exactly when something has changed in it: same hill, fewer lights.
   This is the cheapest strong effect in animation, and it saves a set.
5. **What can stay still?** A held shot with one small change is cheap and often better. Write down what changes.
6. **What does it cost?** Count sets, crowds, and people who appear once. Merge before drawing.

Then read down the framing column. The same framing three times in a row needs a reason.

**Draw the hardest moment first**, back in step 2, before the script is finished. Sketch it, or act it out with whatever is
on the desk. If it can't be shown, the spine has to change, and that is cheap now.

## Key frames

Draw the shots a viewer would need in order to retell the story, usually a third to a half of them. Always
include: the opening image, each person's introduction, each "before" and its "after", the turn, the peak, and the
last image. Go over a half if the changes need it.

**One frame can't prove an order.** "Nobody eats until she sits down" needs three: hands beside full bowls, the girl
sitting, every spoon lifting. If you can only draw one, don't expect a reader to get the rule from it.

**Write a key**, and keep it away from readers. For each frame, two separate columns: what can be *seen*, and what we hope
is *understood*. "An old man looks at his hands" can be tested on a frame. "He is hiding something" can't.

Keep two sets: one with shot numbers for the team, and one numbered 1, 2, 3 with no captions or file names that give
anything away, for the blind test.

## Hearing it and reading it

Plan these with the script, not after it. Which sounds carry meaning, such as a latch that finishes a sentence? They go
in the captions. Is every word on screen big enough, and up long enough, on the smallest screen it will be seen on? What
would someone who can't see the picture miss?

## story.json

The script and board as data, so times and lines can be checked. One file a video. `templates/story.json` is a small
working example.

```json
{
  "title": "...", "seconds": 60, "wpm": 140, "factual": true,
  "lead": "sam",
  "cast": [{"id": "sam", "introduced": "2", "wpm": 130}],
  "returns": [{"thing": "the empty hook", "shots": ["1", "9"], "changed": "it is full the second time"}],
  "scenes": [{
    "id": "A", "name": "The shed", "join": "start",
    "lead_does": "goes to borrow the ladder",
    "lines": [{"id": "a1", "speaker": "sam", "text": "...", "pause": 0.5,
               "claim": "fact", "source": "https://...", "quote": "the sentence that supports it"}],
    "shots": [{"id": "1", "seconds": 5, "framing": "wide", "see": "...", "sound": "...",
               "set": "shed", "cast": ["sam"], "lines": ["a1"], "claim": "none"}]
  }]
}
```

| Field | Means |
|---|---|
| `lead` | a cast id, or `"question"` for an explainer or an inquiry (see `modules.md`) |
| `join` | how a scene follows the one before: `start`, `but`, `therefore`, or `meanwhile` for a real change of place. Any other word is fine with a `join_why` |
| `lead_does` | the lead's choice or action in the scene, or what happens to the question. Leave it empty if there is none; two in a row is flagged |
| `coda` | `true` on a last scene that is only a settle, so it needs no decision |
| `introduced` | the shot where the viewer learns who this is |
| `voice_only` | `true` for someone heard and never seen. Every speaker has to be in the cast |
| `text` on a shot | words on screen, exactly as they will appear |
| `pause` | silence after a line, in seconds. It counts toward the fit, and not as speech |
| `take` | how long the recorded line runs, first word to last. It replaces the estimate |
| `wpm` | speaking pace, for the video or for one voice. Slow telling 110 to 130, ordinary narration 140 to 160 |
| `max_speech` | the share of a scene that speech can fill before you are asked to look, 0.8 unless given |
| `returns` | rule S5 as a list: the thing, its shots in order, and what is different |
| `hold` | why a shot may run past 12 seconds |
| `factual` | `true` for anything that teaches, sells or reports: every line and shot then needs a `claim`. `false` for pure fiction |
| `claim`, `source`, `quote` | on a line or a shot: its kind from rule T1, where it comes from, and the source's own words. Without the words it can't be locked |
| `invented` | on a sourced line or shot: the part we made up, such as "that the horse was lame" |
| `frame` on a shot | its rough picture: a PNG, JPEG, WebP or GIF, as a path beside `story.json`. A list of pictures shares the shot's time equally. Draw on-screen words into it. The whole page can be 15 MB |
| `ask` | the one question that matters most, for the review page |
| `audio` | the sound, voice or effects: an MP3 or WAV as long as the cut |
| `delivery` | how people will get it: `sound`, `captions` (muted, with any words on screen) or `both`. Leave it out only if there is nothing to hear or read |
| `route` | `full`, or `short` (`short.md`) |
| `lock` | the owner's decision, added last (`review.md`) |

`python3 story_check.py --help` lists the files it can make: `--board` and `--voiceover` for people, `--words` for the blind test, and
`--takes` for recording, one text file a line.

An ERROR has to be fixed. A "look" line is a question, and "yes, on purpose" is a fine answer if you write it down.
With an ERROR, no file is written, so the last good board stays as it was. The lines have to be in the same order in the
script and under the shots, or it stops.

Times are estimates until a voice is recorded. Then put each real length in as `take` and run it again. Lines that overlap
are counted one after the other, so two people talking at once will look longer than it is.

Every report and file names the revision it came from. Plain text files stay clean for recording and testing, so a `manifest.json` beside them says
which revision and which line each one is. If two files name different revisions, one is out of date.
