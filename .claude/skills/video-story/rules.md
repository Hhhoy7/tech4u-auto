# The rules

Fourteen rules for any video that tells or explains. Each has a test that takes a few minutes. **From** says
why the rule is here:

- **Research**: published studies point this way. `evidence.md` says how far.
- **Craft**: people who do this well say so.
- **Case**: it went wrong in our own work, in the examples named.
- **Judgement**: it seems right and nothing proves it.

A **gate** rule has to end in a pass, or be excluded with a written reason, before the owner is asked to lock the story.
The total score can't make up for it. A gate nobody has tested is *pending*, and pending isn't a pass.

The numbers only tell you where to look.

## Story

| Rule | Test | From |
|---|---|---|
| **S1. Open on a question**, a promise or a pattern the viewer wants to see through. Plan for about 15 seconds, or 5 in a short. | Read only the opening. Write what the viewer now expects or wants to know. If you can't, or it is "what is this about?", it fails. A late opening is a reason to look, not a fail. | Judgement |
| **S2. Join scenes with "but" or "therefore".** | Say the plot aloud and mark each join. Write down every weak one and what is missing from it. Then take out a middle scene: if nothing after it changes, cut it. A join by time, contrast or rhyme can stay if you can say what it does (`join_why`). | Craft, Research |
| **S3. Something drives every scene.** In a character story, the lead wants one thing and keeps making choices. In an inquiry, the question moves. *Gate* | One column: scene. Next column: what the lead chooses, refuses or does, or what new evidence does to the question. Next: what it changes. A blank for two scenes running fails. So does an action that changes nothing. | Craft, Case (Cessair, a second folktale) |
| **S4. Show what will be lost while it is still there.** *Gate when the ending rests on a loss* | Point to the shot, before the loss, where we enjoy or rely on it. A line that tells us afterwards doesn't count. If nothing is lost, exclude it and say so. Don't invent a loss to pass. | Case (Cessair, a second folktale) |
| **S5. What comes back, comes back changed.** | List the objects, places and phrases you bring back on purpose, with their shots. Say what the last one adds. Same meaning each time fails. A single strong reveal is fine and doesn't belong on the list. | Craft |
| **S6. End on the effect you want, then stop.** Usually that is one quiet image after the peak and no new plot. | Cover the ending from the bottom up, a line at a time. If nothing is lost, that line goes. Try it cut hard and try it held, and keep the shorter one that works. A question for the viewer to answer is an ending. A brand or request card is separate and comes after. | Craft, Case (Cessair) |

**S3 in practice.** A decision can be small: laying a place, keeping quiet, answering the person who asked. A group can
make one together. Watch for a narrator who answers a question put to the lead.

**S4 is most often broken by knowledge the writer has and the viewer lacks.** In one draft the word "husband"
was first heard after he had gone.

## Words

| Rule | Test | From |
|---|---|---|
| **W1. Say the hard fact once, plainly.** No hints, no coy phrasing, no two new names in a sentence. | Read the scene once to someone who can't see the page. They tell you the fact in their own words. If the video needs it exact, say it again another way. A mystery may hold it back, if the brief says so. | Case (Cessair) |
| **W2. You can tell who is speaking.** | Cover the names and read aloud. For one narrator: could this line be in any other video? | Craft |
| **W3. The words do a job the picture doesn't.** They add a cause, a feeling, a doubt or a joke. | For each line, hide the picture, then hide the line. If the same thing is left both times, cut one, or name what the overlap is for: teaching, access, finding your place, a joke. | Craft, Judgement |
| **W4. Leave time to look.** Every line fits its shot, with its pauses. Look twice at a scene over about 80% speech (90% in an explainer). | `story_check.py`, then read it aloud to a clock and put the real times in as `take`. Look at each scene, not the total. | Case (Cessair) |

**W3 has limits.** Teaching studies find that a picture and a voice carrying the same content can help people new
to a subject. In an explainer, let them overlap on the one hard idea.

## Pictures

| Rule | Test | From |
|---|---|---|
| **P1. Every beat that must land does, in every version you promised.** People, actions and changes are the pictures' job unless the brief gives them to the words. *Gate* | The blind test in `review.md`, beat by beat, against the list in the brief. If people will watch it muted, test it muted with its captions. | Case, Craft |
| **P2. The right picture sits under the right word.** Nobody's face under someone else's name, and no picture that gives away a line still to come. | Put each line beside its frame at the moment it is said. Ask who a stranger would think is meant. | Case (Cessair) |
| **P3. Introduce, then change.** We see who someone is, and how a thing was, before either changes. | For each person: the shot where we learn who they are. For each change: the "before" shot. For each object that matters: is it plainly the same one, and who has it now? | Case (Cessair, a toolkit trailer) |

**P2 example.** A portrait of an old man sat under a line about the hero's grandfather, Noah. It was her father.
Every viewer would have taken him for Noah.

## Truth

| Rule | Test | From |
|---|---|---|
| **T1. Know what is sourced and what is made up.** *Gate* | Classify every claim, in words, pictures, on-screen text and what a viewer would conclude. Copy out the sentence that supports it and compare the two. Anything still unresolved is reworded, cut or said to be doubtful. | Judgement |

| Kind | Means | Needs |
|---|---|---|
| `fact` | We say it is true | Source, and its words |
| `tradition` | A story or belief we are passing on, as one | Source, and its words |
| `inference` | We worked it out from a source | What from. Someone who knows the subject should check it |
| `invented` | We made it up | A label, if a viewer could take it for real |
| *mixed* | A sourced line with something added | Its source, and the added part under `invented` |
| `unresolved` | We don't know yet | An answer before the lock |
| `none` | Claims nothing | |

**A source is not a check.** We once wrote "Most people say it's the sea, reflected", with a museum page as its source. The
page says "common misconception". It never says most people. The line had a source and was still wrong.

**Made up doesn't mean harmless.** "Halves your waste" in a film about an invented product is still a claim to the person
watching. This covers a product claim as much as a legend.

## When rules pull against each other

1. T1 wins. Don't fix a story by making something up and calling it true.
2. S3 and S4, where they apply, beat every rule about words and pictures.
3. P1 beats W3. If the picture isn't clear alone, fix the picture before adding a line.
4. W4 beats a good line. Keep the line for another video.
