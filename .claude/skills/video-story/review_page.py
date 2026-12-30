#!/usr/bin/env python3
"""Turn a story.json into one web page that asks a person: is this any good?

    python3 review_page.py story.json review.html
    python3 review_page.py story.json review.html --audio scratch.mp3   # try a sound that story.json doesn't name

The page plays the board as a rough cut, lets the viewer tap when they like it or get lost, asks what they
saw, and gives them text to copy back. Give each person a code and save their text, as it came, in a folder
called "replies" beside story.json: P1.txt, P2.txt, and P1-2.txt if P1 answers again. It is one file. It works offline, and sends nothing anywhere.

A shot's picture is "frame" in story.json: a path beside the story file, or a list of them to share the
shot's time. A shot with no picture shows its description instead, and that is said on the page.
Standard library only, Python 3.10 or later.
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
import wave
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from story_check import check, cues, cut_id, frames_of, question_id, revision, sound_of  # noqa: E402

IMAGES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif"}
SOUNDS = {".mp3": "audio/mpeg", ".wav": "audio/wav"}
LIMIT = 15_000_000


def embed(path: Path, kinds: dict[str, str]) -> str:
    if path.suffix.lower() not in kinds:
        raise ValueError(f"{path.name}: use one of {', '.join(kinds)}")
    if not path.stat().st_size:
        raise ValueError(f"{path.name} is empty")
    return f"data:{kinds[path.suffix.lower()]};base64,{base64.b64encode(path.read_bytes()).decode()}"


def check_wav(path: Path, seconds: float) -> None:
    try:
        with wave.open(str(path), "rb") as w:
            length = w.getnframes() / w.getframerate()
    except (wave.Error, EOFError, ZeroDivisionError) as e:
        raise ValueError(f"{path.name} isn't a WAV that a browser can play: {e}") from e
    if abs(length - seconds) > 1:
        raise ValueError(f"{path.name} runs {length:.1f} s and the cut is {seconds:g} s; they have to match")


def page_data(story: dict, folder: Path, audio: Path | None) -> dict:
    pictures: dict[str, int] = {}
    images: list[str] = []
    shots = []
    for sc in story["scenes"]:
        for sh, lines in cues(sc):
            for f in frames_of(sh):
                if f not in pictures:
                    pictures[f] = len(images)
                    images.append(embed(folder / f, IMAGES))
            shots.append({"id": sh["id"], "seconds": sh["seconds"], "see": sh.get("see", ""), "text": sh.get("text", ""),
                          "frames": [pictures[f] for f in frames_of(sh)],
                          "lines": [[ln["speaker"], ln["text"]] for ln in lines]})
    return {"title": story.get("title", ""), "revision": revision(story), "cut": cut_id(story, folder, audio), "shots": shots, "images": images,
            "ask": " ".join(story.get("ask", "").split()), "question": question_id(story), "delivery": story.get("delivery", ""), "voices": len({s for sh in shots for s, _ in sh["lines"]}),
            "audio": embed(audio, SOUNDS) if audio else ""}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("story", type=Path)
    ap.add_argument("page", type=Path)
    ap.add_argument("--audio", type=Path, help="an .mp3 or .wav as long as the cut, in place of \"audio\" in story.json")
    a = ap.parse_args()
    try:
        story = json.loads(a.story.read_text(encoding="utf-8"))
        folder = a.story.resolve().parent
        # an old lock is no reason not to show a new cut
        r = check({k: v for k, v in story.items() if k != "lock"} if isinstance(story, dict) else story, folder)
        if r.errors:
            raise ValueError("fix these first:\n  " + "\n  ".join(r.errors))
        if a.page.suffix.lower() not in (".html", ".htm"):
            raise ValueError("the page's name should end in .html")
        audio = a.audio or sound_of(story, folder)
        if audio and audio.suffix.lower() == ".wav":
            check_wav(audio, r.facts["seconds"])
        data = page_data(story, folder, audio)
        # "<" is escaped so that no line of a script can close the page's own script tag
        text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
        page = (Path(__file__).resolve().parent / "templates" / "review-page.html").read_text(encoding="utf-8").replace("/*DATA*/null", text, 1)
        if len(page.encode()) > LIMIT:
            raise ValueError(f"the page would be over {LIMIT // 1_000_000} MB; use smaller pictures")
        a.page.write_text(page, encoding="utf-8")
    except (OSError, ValueError) as e:
        print(f"no page written: {e}", file=sys.stderr)
        return 1
    bare = [s["id"] for s in data["shots"] if not s["frames"]]
    print(f"{a.page}: {r.facts['length']}, revision {data['revision']}, cut {data['cut']}")
    if a.audio and data["cut"] != r.facts["cut"]:
        print("This sound isn't the one in story.json. Put it there as \"audio\" or replies about this page won't count.")
    if story.get("delivery") in ("sound", "both") and not audio:
        print("It has no sound yet. Use this page to find faults; replies to it can't count toward the lock.")
    if bare:
        print(f"{len(bare)} of {len(data['shots'])} shots have no picture and show a description: {', '.join(bare)}. "
              "Draw them before the page that counts.")
    print("Now give it to a person.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
