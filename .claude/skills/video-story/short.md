# The short route

For a simple, low-risk video of about a minute or less. One sheet, three beats, one new person.

1. **Agree it.** Fill in the top of `templates/short.md`: one viewer, one thing they should be able to say, do or feel, the last image,
   and any claim. Ask the owner "Is this worth making?" If they can't be reached, mark it provisional and carry on.
2. **Sketch and time it.** Start with three frames: setup, turn, result. Add any the viewer needs to see the order of things, such as a hand
   letting go. If there are words, read them once to a clock.
3. **Make `story.json`** from `templates/story.json`. At the top, set `"route": "short"`, and set `ask` to the one question that matters, such as
   "What came back?". A silent, made-up one can be this small:

   ```json
   {"title": "The Bus", "route": "short", "seconds": 7, "factual": false, "ask": "Who was the bus for?", "scenes": [{"id": "A", "shots": [
     {"id": "1", "seconds": 3, "see": "A cat and a chick wait", "frame": "frames/1.png"},
     {"id": "2", "seconds": 4, "see": "A tiny bus comes. The chick gets on", "frame": ["frames/2.png", "frames/3.png"]}]}]}
   ```

   Also at the top: `"factual": false` if it is all made up. If it states facts, `true`, and give every line and shot a `claim` (`rules.md`, T1).
   `"delivery": "sound"` if anything has to be heard, words or effects, with `"audio": "voice.mp3"`. `"captions"` if it has words and plays muted.
   With no words and no sound, leave both out.

   Run these from the folder `story.json` is in, with `SKILL` as the path to this one:

   ```sh
   python3 "$SKILL/story_check.py" story.json                # until there are no errors
   python3 "$SKILL/review_page.py" story.json review.html
   ```
4. **Ask one new person**, or two if it is promised with sound and muted. Send them `review.html`. Save everything they send back as `replies/P1.txt` beside `story.json`, and keep their message.
   If they miss the point, fix that shot and find someone else.
5. **The owner decides** (`review.md`, "The lock").

**You can skip** the points table, the other forms, and with no words, everything about voices. **You can't skip** classifying claims,
the new person, or the owner.

**Check these five:** something drives every scene (S3), the scenes join with "but" or "therefore" (S2), anything lost is seen first (S4), the point can be got
from the version people will play (P1), and every claim is one its source makes (T1). All but S2 are gates in the lock. S2 is for you.

**Move to the full route** if two people miss the same thing, or if a wrong idea could hurt someone.
