#!/usr/bin/env python3
"""Check a story.json: the parts of a script and board that can be counted.

    python3 story_check.py story.json                      # report, exit 1 on an error
    python3 story_check.py story.json --json               # the same, for another program
    python3 story_check.py story.json --board BOARD.md     # the shot list, as a table
    python3 story_check.py story.json --voiceover VO.md    # the narration, for people to read
    python3 story_check.py story.json --takes DIR          # one text file a line, only what is spoken
    python3 story_check.py story.json --words WORDS.txt    # the words alone, no names, for the blind test

What viewers send back from the review page is saved, as it came, in a folder called "replies" beside story.json.
Standard library only, Python 3.10 or later. The format is in storyboard.md.

It cannot tell whether a story is good, or whether a source says what a line says it does. It finds
words that do not fit their time, a board and script that disagree, facts nobody has classified, scenes
where nothing drives the story, and cuts nobody has watched. It can't tell who really wrote a reply, or whether two of them are one person.
If there is an error, no file is written.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import tempfile
from pathlib import Path

DEFAULT_WPM = 140
FAST_WPM = 170        # above this, listen before you trust it
FULL_SCENE = 0.80     # voice as a share of a scene; above this, look for air
LONG_SHOT = 12        # seconds; a longer hold needs a reason written down
JOINS = {"but", "therefore", "meanwhile"}
CLAIMS = {"fact", "tradition", "inference", "invented", "unresolved", "none"}
NEED_SOURCE = {"fact", "tradition", "inference"}
ROUTES = {"full": 3, "short": 1}      # how many new viewers each route needs
DELIVERY = {"sound", "captions", "both"}
GATES = ("S3", "S4", "P1", "T1", "viewers")
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def words(text: str) -> int:
    return len([w for w in text.split() if any(c.isalnum() for c in w)])


def clock(seconds: float) -> str:
    s = round(seconds)
    return f"{s // 60}:{s % 60:02d}"


def same(x: object) -> object:
    """6 and 6.0 are the same length of time, so they have to give the same name."""
    if isinstance(x, dict):
        return {k: same(v) for k, v in x.items()}
    if isinstance(x, list):
        return [same(v) for v in x]
    return float(x) if isinstance(x, int) and not isinstance(x, bool) else x


def revision(story: dict) -> str:
    """A short name for this exact story. It changes when anything but the lock changes."""
    body = same({k: v for k, v in story.items() if k != "lock"})
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:8]


def frames_of(shot: dict) -> list[str]:
    f = shot.get("frame") or []
    return [f] if isinstance(f, str) else f


def sound_of(story: dict, folder: Path) -> Path | None:
    """The recording people will hear. A cut shown muted has none, even if a scratch voice was made for it."""
    return folder / story["audio"] if story.get("audio") and story.get("delivery") != "captions" else None


def modes(story: dict) -> set[str]:
    """How a viewer has to have played it: "sound", "captions" (muted, with lines to read) or "silent" (muted, no lines)."""
    muted = "captions" if any(sc.get("lines") for sc in story["scenes"]) else "silent"
    delivery = story.get("delivery") or ("sound" if story.get("audio") else "captions")
    return {"sound": {"sound"}, "captions": {muted}, "both": {"sound", muted}}[delivery]


def people_needed(story: dict) -> int:
    return max(ROUTES[story.get("route", "full")], len(modes(story)))


def question_id(story: dict) -> str:
    """A short name for the whole question, so an answer to a longer one can't pass for an answer to this one."""
    ask = " ".join(story.get("ask", "").split())
    return hashlib.sha256(ask.encode()).hexdigest()[:8] if ask else "none"


def cut_id(story: dict, folder: Path, audio: Path | None = None) -> str:
    """A short name for what a viewer sees and hears: pictures, times, words and sound, by their contents."""
    def digest(path: Path) -> str:
        data = path.read_bytes()
        if not data:
            raise ValueError(f"{path.name} is empty")
        return hashlib.sha256(data).hexdigest()

    audio = audio or sound_of(story, folder)
    shown = [{"seconds": float(sh["seconds"]), "frames": [digest(folder / f) for f in frames_of(sh)],
              "card": "" if frames_of(sh) else [sh.get("see", ""), sh.get("text", "")],
              "lines": [[ln["speaker"], ln["text"]] for ln in lns]}
             for sc in story["scenes"] for sh, lns in cues(sc)]
    body = json.dumps([shown, digest(audio) if audio else ""], ensure_ascii=False)
    return hashlib.sha256(body.encode()).hexdigest()[:8]


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.notes: list[str] = []
        self.facts: dict = {}

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def note(self, msg: str) -> None:
        self.notes.append(msg)


# --- shape: is this a story.json at all? ------------------------------------------------------------

def shape(story: object, r: Report) -> None:
    """Every field has the right type. Later checks rely on this, so they only run when it passes."""

    def field(obj: dict, where: str, key: str, kind: str, required: bool = False) -> None:
        if key not in obj:
            if required:
                r.error(f"{where}: \"{key}\" is missing")
            return
        v = obj[key]
        number = isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
        ok, want = {
            "id": (isinstance(v, str) and bool(ID.fullmatch(v)), "an id in quotes: letters, digits, . _ -"),
            "text": (isinstance(v, str), "text"),
            "said": (isinstance(v, str) and bool(v.strip()), "text that isn't empty"),
            "bool": (isinstance(v, bool), "true or false"),
            "positive": (number and v > 0, "a number above 0"),
            "zero up": (number and v >= 0, "0 or more"),
            "share": (number and 0 < v <= 1, "a number above 0 and up to 1"),
            "ids": (isinstance(v, list) and all(isinstance(i, str) for i in v), "a list of ids in quotes"),
            "claim": (isinstance(v, bool) or (isinstance(v, str) and v in CLAIMS), "one of " + ", ".join(sorted(CLAIMS))),
            "object": (isinstance(v, dict), "an object"),
            "route": (isinstance(v, str) and v in ROUTES, "one of " + ", ".join(ROUTES)),
            "delivery": (isinstance(v, str) and v in DELIVERY, "one of " + ", ".join(sorted(DELIVERY))),
        }[kind]
        if not ok:
            r.error(f"{where}: \"{key}\" is {json.dumps(v, ensure_ascii=False)[:40]}; it must be {want}")

    def items(obj: dict, where: str, key: str) -> list[tuple[str, dict]]:
        v = obj.get(key, [])
        if not isinstance(v, list):
            r.error(f"{where}: \"{key}\" must be a list")
            return []
        out = []
        for i, x in enumerate(v, 1):
            name = f"{where}, {key} {i}" if where != "story" else f"{key} {i}"
            if not isinstance(x, dict):
                r.error(f"{name}: must be an object")
            else:
                out.append((name + (f" ({x['id']})" if isinstance(x.get("id"), str) else ""), x))
        return out

    def claim_fields(obj: dict, where: str) -> None:
        field(obj, where, "claim", "claim")
        for k in ("source", "quote", "invented"):
            field(obj, where, k, "text")

    if not isinstance(story, dict):
        r.error("the file must hold one object")
        return
    for k, kind in (("title", "text"), ("seconds", "positive"), ("wpm", "positive"), ("max_speech", "share"),
                    ("lead", "text"), ("ask", "text"), ("audio", "said"), ("route", "route"), ("delivery", "delivery"), ("factual", "bool"), ("lock", "object")):
        field(story, "story", k, kind)
    for where, c in items(story, "story", "cast"):
        field(c, where, "id", "id", True)
        field(c, where, "wpm", "positive")
        field(c, where, "introduced", "text")
        field(c, where, "voice_only", "bool")
    for where, p in items(story, "story", "returns"):
        field(p, where, "thing", "said", True)
        field(p, where, "shots", "ids", True)
        field(p, where, "changed", "text")
    if "seen_by" in story:
        r.error("story: \"seen_by\" isn't used; save each viewer's reply, as it came, in the replies folder")
    for where, sc in items(story, "story", "scenes"):
        field(sc, where, "id", "id", True)
        for k in ("name", "join", "join_why", "lead_does"):
            field(sc, where, k, "text")
        field(sc, where, "coda", "bool")
        for w, ln in items(sc, where, "lines"):
            field(ln, w, "id", "id", True)
            field(ln, w, "speaker", "text", True)
            field(ln, w, "text", "said", True)
            field(ln, w, "pause", "zero up")
            field(ln, w, "take", "positive")
            claim_fields(ln, w)
        for w, sh in items(sc, where, "shots"):
            field(sh, w, "id", "id", True)
            field(sh, w, "seconds", "positive", True)
            for k in ("framing", "see", "sound", "set", "hold", "text"):
                field(sh, w, k, "text")
            field(sh, w, "cast", "ids")
            field(sh, w, "frame", "ids" if isinstance(sh.get("frame"), list) else "said")
            field(sh, w, "lines", "ids")
            claim_fields(sh, w)


# --- the checks -------------------------------------------------------------------------------------

def check(story: dict, folder: Path | None = None) -> Report:
    r = Report()
    shape(story, r)
    if r.errors:
        return r
    scenes = story.get("scenes", [])
    if not scenes:
        r.error("no scenes")
        return r
    cast: dict[str, dict] = {}
    for c in story.get("cast", []):
        if c["id"] in cast:
            r.error(f"cast id {c['id']} is used twice")
        cast[c["id"]] = c
    lead = story.get("lead")
    default_wpm = story.get("wpm") or DEFAULT_WPM
    full = story.get("max_speech") or FULL_SCENE
    if cast and lead not in cast and lead != "question":
        r.error(f"lead '{lead}' is not in the cast; use a cast id, or \"question\" for an inquiry or an explainer")

    # ids are unique, every line sits in exactly one shot of its own scene, and both lists agree on the order
    shot_order: list[str] = []
    all_lines: dict[str, dict] = {}
    scene_ids: set[str] = set()
    for sc in scenes:
        sid = sc["id"]
        if sid in scene_ids:
            r.error(f"scene id {sid} is used twice")
        scene_ids.add(sid)
        for ln in sc.get("lines", []):
            if ln["id"] in all_lines:
                r.error(f"line {ln['id']} is used twice")
            all_lines[ln["id"]] = ln
            if ln["speaker"] not in cast:
                r.error(f"line {ln['id']}: speaker '{ln['speaker']}' is not in the cast; "
                        "add them, with \"voice_only\" if they are never seen")
        cues: list[str] = []
        for sh in sc.get("shots", []):
            if sh["id"] in shot_order:
                r.error(f"shot {sh['id']} is used twice")
            shot_order.append(sh["id"])
            cues += sh.get("lines", [])
            for who in sh.get("cast", []):
                if who not in cast:
                    r.error(f"shot {sh['id']}: '{who}' is not in the cast")
        own = [ln["id"] for ln in sc.get("lines", [])]
        for lid in own:
            if lid not in cues:
                r.error(f"scene {sid}: line {lid} has no shot under it")
        for lid in dict.fromkeys(cues):
            if lid not in own:
                r.error(f"scene {sid}: a shot names line {lid}, which is not in this scene")
            if cues.count(lid) > 1:
                r.error(f"scene {sid}: line {lid} is under {cues.count(lid)} shots; split the line at the cut")
        if sorted(cues) == sorted(own) and cues != own:
            r.error(f"scene {sid}: the shots play the lines as {', '.join(cues)} and the script has them as "
                    f"{', '.join(own)}; make them agree")
        if not sc.get("shots"):
            r.error(f"scene {sid} has no shots")

    # time: a recorded take beats an estimate, and silence is not speech
    def pace(ln: dict) -> float:
        return cast.get(ln["speaker"], {}).get("wpm") or default_wpm

    def voiced(ln: dict) -> float:
        return ln.get("take") or words(ln["text"]) / pace(ln) * 60

    def pause(ln: dict) -> float:
        return ln.get("pause") or 0

    total = voice_total = pause_total = 0.0
    table = []
    for sc in scenes:
        lines = sc.get("lines", [])
        secs = sum(sh["seconds"] for sh in sc.get("shots", []))
        voice, quiet = sum(map(voiced, lines)), sum(map(pause, lines))
        share = voice / secs if secs else 0
        table.append({"scene": sc["id"], "name": sc.get("name", ""), "start": clock(total), "seconds": secs,
                      "words": sum(words(ln["text"]) for ln in lines), "speech_share": round(share, 2),
                      "voice_seconds": round(voice, 1), "pause_seconds": round(quiet, 1),
                      "free_seconds": round(secs - voice - quiet, 1)})
        if share > full:
            r.warn(f"scene {sc['id']} is {share:.0%} speech; over {full:.0%}, check there is time to look")
        for sh in sc.get("shots", []):
            lns = [all_lines[i] for i in sh.get("lines", []) if i in all_lines]
            need = sum(voiced(ln) + pause(ln) for ln in lns)
            if lns and need > sh["seconds"] + 0.05:
                n = sum(words(ln["text"]) for ln in lns)
                room = sh["seconds"] - sum(map(pause, lns))
                measured = all(ln.get("take") for ln in lns)
                if any(ln.get("take") for ln in lns) and not measured:
                    # a recording can't be squeezed, so only the lines without one can go faster
                    room -= sum(ln.get("take") or 0 for ln in lns)
                    n = sum(words(ln["text"]) for ln in lns if not ln.get("take"))
                rate = n / room * 60 if room > 0.05 else math.inf
                n = sum(words(ln["text"]) for ln in lns)
                msg = (f"shot {sh['id']}: {n} words need {need:.1f} s and the shot is {sh['seconds']:g} s "
                       + ("(measured)" if measured else
                          f"(it would take {rate:.0f} words a minute)" if rate < math.inf else
                          "(the pauses and recorded lines alone fill it)"))
                (r.error if measured or rate > FAST_WPM else r.warn)(msg)
            if sh["seconds"] > LONG_SHOT and not sh.get("hold"):
                r.warn(f"shot {sh['id']} runs {sh['seconds']:g} s; say why in \"hold\", or cut it")
        total += secs
        voice_total += voice
        pause_total += quiet

    # pace is a separate question from fit
    for who in dict.fromkeys(ln["speaker"] for ln in all_lines.values() if not ln.get("take")):
        wpm = cast.get(who, {}).get("wpm") or default_wpm
        if wpm > FAST_WPM:
            r.warn(f"{who} is planned at {wpm:g} words a minute, over {FAST_WPM}; record a line and listen")
    for lid, ln in all_lines.items():
        if ln.get("take") and words(ln["text"]) >= 5 and words(ln["text"]) / ln["take"] * 60 > FAST_WPM:
            r.warn(f"line {lid} was recorded at {words(ln['text']) / ln['take'] * 60:.0f} words a minute; "
                   "check someone new can follow it")

    target = story.get("seconds")
    if target and abs(total - target) > 0.5:
        r.error(f"the shots add up to {total:g} s and the target is {target:g} s")

    # story: joins, what drives it, things that come back
    idle: list[str] = []
    for i, sc in enumerate(scenes):
        join = sc.get("join")
        if i == 0:
            if join not in (None, "start"):
                r.warn(f"scene {sc['id']} is first; its join should be \"start\"")
        elif join not in JOINS and not (join and sc.get("join_why", "").strip()):
            r.warn(f"scene {sc['id']} joins the one before with '{join or 'nothing'}'; use \"but\" or \"therefore\", "
                   "or say why in \"join_why\"")
        if (sc.get("lead_does") or "").strip():
            idle = []
        elif not sc.get("coda"):
            idle.append(sc["id"])
            if len(idle) == 2:
                r.warn(f"scenes {idle[0]} and {idle[1]}: nothing drives two scenes running (\"lead_does\" is empty)")

    pos = {s: i for i, s in enumerate(shot_order)}
    for p in story.get("returns", []):
        shots = p["shots"]
        missing = [s for s in shots if s not in pos]
        if missing:
            r.error(f"'{p['thing']}' points to missing shots: {', '.join(missing)}")
        elif len(set(shots)) != len(shots):
            r.error(f"'{p['thing']}' names the same shot twice; a return needs different shots")
        elif len(shots) < 2:
            r.error(f"'{p['thing']}' appears once; a return needs an earlier shot")
        elif [pos[s] for s in shots] != sorted(pos[s] for s in shots):
            r.error(f"'{p['thing']}' lists its shots out of order")
        elif not p.get("changed"):
            r.warn(f"'{p['thing']}' comes back, but \"changed\" does not say what is different")

    # people: seen before they are introduced
    for cid, c in cast.items():
        seen = [sh["id"] for sc in scenes for sh in sc.get("shots", []) if cid in sh.get("cast", [])]
        intro = c.get("introduced")
        if not seen:
            if not c.get("voice_only"):
                r.warn(f"{cid} is in the cast and in no shot")
        elif not intro:
            r.warn(f"{cid} is on screen from shot {seen[0]} and nothing says where the viewer learns who they are")
        elif intro not in pos:
            r.error(f"{cid}: 'introduced' names a missing shot, {intro}")
        elif pos[intro] - pos[seen[0]] > 1:
            r.warn(f"{cid} is on screen from shot {seen[0]} and introduced in {intro}, "
                   f"{pos[intro] - pos[seen[0]]} shots later")

    unresolved = check_claims(story, r)
    cut, audience = "", Audience()
    if folder:
        try:
            cut = cut_id(story, folder)
            audience = read_replies(story, folder, cut)
        except (OSError, ValueError) as e:
            # fine while drafting, as frames come after the board; with no cut to name, it can't be locked
            r.warn(f"can't read a picture, sound or reply, so there is no cut to show anyone yet: {e}")
    if story.get("route") == "short" and total > 75:
        r.warn(f"the short route is for about a minute or less, and this is {clock(total)}")
    for text in audience.doubts:
        r.warn(text)
    check_lock(story, r, unresolved, cut, audience)

    sets: dict[str, int] = {}
    for sc in scenes:
        for sh in sc.get("shots", []):
            sets[sh.get("set", "?")] = sets.get(sh.get("set", "?"), 0) + 1
    r.facts = {
        "title": story.get("title", ""), "revision": revision(story), "cut": cut,
        "status": "locked" if story.get("lock") and not r.errors else "provisional",
        "seconds": total, "length": clock(total), "shots": len(shot_order),
        "words": sum(words(ln["text"]) for ln in all_lines.values()),
        "speech_share": round(voice_total / total, 2) if total else 0,
        "voice_seconds": round(voice_total, 1), "pause_seconds": round(pause_total, 1),
        "lines_measured": sum(bool(ln.get("take")) for ln in all_lines.values()), "lines": len(all_lines),
        "people": audience.watched, "people_new": len(audience.new), "people_needed": people_needed(story),
        "replies_not_counted": audience.skipped,
        "sets": dict(sorted(sets.items(), key=lambda kv: -kv[1])), "scenes": table,
    }
    return r


def check_claims(story: dict, r: Report) -> list[str]:
    """Every line and picture in a factual video is classified. Returns the ones still unresolved."""
    cues = [(f"line {ln['id']}", ln) for sc in story["scenes"] for ln in sc.get("lines", [])]
    cues += [(f"shot {sh['id']}", sh) for sc in story["scenes"] for sh in sc.get("shots", [])]
    kinds = {name: "fact" if c.get("claim") is True else "none" if c.get("claim") is False else c.get("claim")
             for name, c in cues}
    bare = [n for n, c in cues if kinds[n] in NEED_SOURCE and not (c.get("source") or "").strip()]
    if bare:
        r.error("claims with no source: " + ", ".join(bare))
    unquoted = [n for n, c in cues if kinds[n] in ("fact", "tradition") and c.get("source") and not (c.get("quote") or "").strip()]
    if unquoted:
        r.warn("nobody has copied out what the source says (\"quote\"), so check the wording of: " + ", ".join(unquoted))
    unresolved = [n for n in kinds if kinds[n] == "unresolved"]
    if unresolved:
        r.warn("still to be verified, reworded or cut: " + ", ".join(unresolved))
    unresolved += unquoted
    if story.get("factual"):
        loose = [n for n in kinds if kinds[n] is None]
        if loose:
            r.warn("nobody has said whether these state a fact (\"claim\"): " + ", ".join(loose))
            unresolved += loose
    elif "factual" not in story:
        r.note("\"factual\" isn't set, so unmarked claims are not looked for. Set it to true for anything that teaches, "
               "sells or reports, and false for pure fiction.")
    return unresolved


# --- people and the lock ----------------------------------------------------------------------------

class Audience:
    def __init__(self) -> None:
        self.watched = 0                 # everyone who sent a whole reply about this cut
        self.new: dict[str, str] = {}    # code: how it was played, for people it was new to
        self.skipped: list[str] = []     # replies that don't count, and why
        self.doubts: list[str] = []      # for the person running the test to look into


def read_reply(path: Path, story: dict) -> dict:
    """One saved reply. The page's labels alone prove nothing, so this looks for the answers as well."""
    lines = [x.strip() for x in path.read_text(encoding="utf-8-sig").splitlines()]
    if "VIEWER FEEDBACK" not in lines:
        raise ValueError("not a reply from the review page")
    lines = lines[lines.index("VIEWER FEEDBACK") + 1:]
    gap = lines.index("") if "" in lines else len(lines)
    head = {k.strip().lower(): v.strip() for k, _, v in (x.partition(":") for x in lines[:gap])}
    # a mail program may have wrapped the lines, so the answers are found by the words around them
    body = " ".join(" ".join(lines[gap:]).split())

    def between(start: str, end: str) -> str:
        found = body.partition(start)[2]
        text = found.partition(end)[0].strip() if end in found else ""
        return "" if text == "(blank)" else text

    ask = " ".join(story.get("ask", "").split())
    code, _, again = path.stem.rpartition("-") if re.search(r"-\d+$", path.stem) else (path.stem, "", "0")
    told = between("What happened, in their words:", "Waiting to find out:").partition("Then we asked:")[0].strip()
    return {"file": path.name, "code": code.casefold(), "turn": int(again), "id": head.get("reply", ""),
            "name": head.get("from", ""), "cut": head.get("cut", ""), "watched": head.get("watched", ""),
            "new": head.get("viewer") == "new", "played": head.get("played", ""),
            "whole": bool(told and head.get("reply")) and "END OF FEEDBACK" in body.partition("While watching:")[2],
            "answered": head.get("complete") == "yes" and head.get("question") == question_id(story) and (
                not ask or bool(between(f"Then we asked: {ask}", "Waiting to find out:")))}


def read_replies(story: dict, folder: Path, cut: str) -> Audience:
    """Count people from the replies they sent. The file's name says who: P1.txt, and P1-2.txt if P1 answers again."""
    out = Audience()
    replies = []
    for path in sorted((folder / "replies").glob("*")):
        if path.name.startswith(".") or path.is_dir():
            continue
        try:
            if path.suffix.lower() != ".txt":
                raise ValueError("save it as a .txt file")
            replies.append(read_reply(path, story))
        except UnicodeDecodeError:
            out.skipped.append(f"{path.name}: can't be read; save it as UTF-8 text")
        except (OSError, ValueError) as e:
            out.skipped.append(f"{path.name}: {e}")

    people: dict[str, list[dict]] = {}
    ids: set[str] = set()
    replies.sort(key=lambda x: (not x["whole"], x["turn"], x["file"]))      # of two copies, keep the whole one
    for x in replies:
        if x["id"] and x["id"] in ids:
            out.skipped.append(f"{x['file']}: the same reply twice")
            continue
        ids.add(x["id"])
        people.setdefault(x["code"], []).append(x)

    names: dict[str, list[str]] = {}
    for code, theirs in people.items():
        # only the first viewing can be a fresh one; a later reply can still answer a question we changed
        theirs.sort(key=lambda x: (x["watched"], x["turn"]))
        first = theirs[0]
        here = [x for x in theirs if x["cut"] == cut and x["whole"]]
        out.watched += bool(here)
        why = ("about another cut" if first["cut"] != cut else
               "part of it is missing; copy the whole reply, down to END OF FEEDBACK" if not first["whole"] else
               "they know the story or help to make it" if not first["new"] else
               f"played as \"{first['played']}\", and it needs {' or '.join(sorted(modes(story)))}" if first["played"] not in modes(story) else
               "" if any(x["answered"] for x in here) else
               "it doesn't answer everything the page asks now; send them the page again")
        if why:
            out.skipped.append(f"{first['file']}: {why}")
            out.skipped += [f"{x['file']}: {code} had already seen it" for x in theirs[1:]]
        else:
            out.new[code] = first["played"]
            if first["name"]:
                names.setdefault(first["name"].casefold(), []).append(code)
    for name, codes in names.items():
        if len(codes) > 1:
            out.doubts.append(f"{', '.join(codes)} all gave the name \"{name}\"; check they are different people")
    return out


def check_lock(story: dict, r: Report, unresolved: list[str], cut: str, audience: Audience) -> None:
    """A lock is the owner's decision about one exact cut, after every gate has a result."""
    lock = story.get("lock")
    if not lock:
        return
    for k in ("by", "date", "words", "revision", "cut"):
        if not isinstance(lock.get(k), str) or not lock[k].strip():
            r.error(f"lock: \"{k}\" is missing")
    for k, now in (("revision", revision(story)), ("cut", cut)):
        if lock.get(k) and lock[k] != now:
            r.error(f"lock: it was given to {k} {lock[k]} and this is {now or 'unknown'}; recheck what changed and ask the owner again")
    gates = lock.get("gates") if isinstance(lock.get("gates"), dict) else {}
    for g in GATES:
        state = gates.get(g)
        if g == "S4" and isinstance(state, str) and re.match(r"excluded: *\S", state):
            continue
        if state != "pass":
            r.error(f"lock: gate {g} is '{state or 'pending'}'; it needs \"pass\"" + (", or \"excluded: <reason>\"" if g == "S4" else ""))
    need = people_needed(story)
    if len(audience.new) < need:
        r.error(f"lock: {len(audience.new)} of {need} people new to the story have sent a complete reply about this cut")
    if (story.get("audio") or any(sc.get("lines") for sc in story["scenes"])) and "delivery" not in story:
        r.error("lock: \"delivery\" isn't set, so nobody has said whether people will hear it or read it")
    if story.get("delivery") in ("sound", "both") and not story.get("audio"):
        r.error("lock: it will be shown with sound, and \"audio\" names no recording")
    unseen = modes(story) - set(audience.new.values())
    if audience.new and unseen:
        r.error(f"lock: nobody new has watched it as \"{', '.join(sorted(unseen))}\", and it is promised that way")
    bare = [sh["id"] for sc in story["scenes"] for sh in sc.get("shots", []) if not frames_of(sh)]
    if bare:
        r.error("lock: these shots have no picture, so nobody has watched the whole cut: " + ", ".join(bare))
    if "factual" not in story:
        r.error("lock: \"factual\" isn't set, so nobody has said whether this video states facts")
    if unresolved:
        r.error("lock: claims are unresolved: " + ", ".join(unresolved))


# --- what comes out ---------------------------------------------------------------------------------

def text_report(r: Report) -> str:
    f = r.facts
    out = []
    if f:
        out.append(f"{f['title']}: {f['length']}, {f['shots']} shots, {len(f['sets'])} sets, {f['words']} words, "
                   f"{f['speech_share']:.0%} speech ({f['voice_seconds']:g} s of voice, {f['pause_seconds']:g} s of pauses)")
        out.append(f"revision {f['revision']}, cut {f['cut'] or 'unknown'}, {f['status']}. {f['lines_measured']} of {f['lines']} lines timed from a recording")
        out.append(f"Watched by {f['people']}. New to the story: {f['people_new']} of the {f['people_needed']} it needs"
                   if f["people"] else "NO PERSON HAS WATCHED THIS CUT. Make a page with review_page.py and ask one.")
        out += [f"  not counted: {x}" for x in f["replies_not_counted"]]
        out.append("")
        out.append(f"{'scene':<8}{'start':>6}{'secs':>6}{'words':>7}{'speech':>8}{'pauses':>8}{'free':>7}  name")
        for s in f["scenes"]:
            out.append(f"{s['scene']:<8}{s['start']:>6}{s['seconds']:>6g}{s['words']:>7}{s['speech_share']:>8.0%}"
                       f"{s['pause_seconds']:>8g}{s['free_seconds']:>7g}  {s['name']}")
        out.append("")
        out.append("sets: " + ", ".join(f"{k} ({v})" for k, v in f["sets"].items()))
        out.append("")
    out += [f"ERROR  {e}" for e in r.errors] + [f"look   {w}" for w in r.warnings] + [f"note   {n}" for n in r.notes]
    if not r.errors and not r.warnings:
        out.append("Nothing to fix. This says the board is consistent, not that the story works.")
    return "\n".join(out)


def cues(sc: dict) -> list[tuple[dict, list[dict]]]:
    """Each shot with its lines. Every export is built from this, so they can't disagree about order."""
    lines = {ln["id"]: ln for ln in sc.get("lines", [])}
    return [(sh, [lines[i] for i in sh.get("lines", [])]) for sh in sc.get("shots", [])]


def stamp(story: dict) -> str:
    return f"<!-- made by story_check.py from revision {revision(story)}; change story.json, not this file -->"


def literal(text: object) -> str:
    """Exact words, safe in Markdown: a title that says <NAME> or *STAR* has to come out saying that."""
    return "<br>".join(re.sub(r"([\\`*_\[\]<>|~&$])", r"\\\1", str(text)).splitlines())


def board(story: dict) -> str:
    out = [f"# {literal(story.get('title', ''))}: shot list", "", stamp(story), "",
           "| Shot | Start | Secs | Framing | What we see | Words | Sound | Set |", "|---|---|---|---|---|---|---|---|"]
    t = 0.0
    for sc in story["scenes"]:
        for sh, lns in cues(sc):
            said = [f"{ln['speaker'].upper()}: {ln['text']}" for ln in lns]
            if sh.get("text"):
                said.append(f"ON SCREEN: {sh['text']}")
            row = [sh["id"], clock(t), f"{sh['seconds']:g}", sh.get("framing", ""), sh.get("see", ""), " ".join(said),
                   sh.get("sound", ""), sh.get("set", "")]
            out.append("| " + " | ".join(literal(c) for c in row) + " |")
            t += sh["seconds"]
    return "\n".join(out) + "\n"


def voiceover(story: dict) -> str:
    out = [f"# {literal(story.get('title', ''))}: voiceover script", "", stamp(story), ""]
    for i, sc in enumerate(story["scenes"], 1):
        secs = sum(sh["seconds"] for sh in sc.get("shots", []))
        out += [f"## {i}. {literal(sc.get('name') or sc['id'])} ({secs:g}s)", ""]
        said = [ln for _, lns in cues(sc) for ln in lns]
        for ln in said:
            rest = f" [pause {ln['pause']:g}s]" if ln.get("pause") else ""
            out += [f"**{literal(ln['speaker'].upper())}:** {literal(ln['text'])}{rest}", ""]
        if not said:
            out += ["(no words)", ""]
    return "\n".join(out)


def manifest(story: dict, files: list[tuple[str, dict]]) -> str:
    """What the plain files can't say themselves without spoiling a recording or a blind test."""
    return json.dumps({"revision": revision(story), "lines": [
        {"file": f, "line": ln["id"], "speaker": ln["speaker"], "text": ln["text"]} for f, ln in files]},
        indent=1, ensure_ascii=False) + "\n"


def spoken(story: dict) -> list[dict]:
    return [ln for sc in story["scenes"] for _, lns in cues(sc) for ln in lns]


def write_all(files: dict[Path, str]) -> None:
    """Write every file, or none: each is finished beside its target before any target is replaced."""
    ready: list[tuple[str, Path]] = []
    try:
        for path, text in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.is_dir():
                raise OSError(f"{path} is a folder")
            fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".story_check_")
            ready.append((tmp, path))
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            os.chmod(tmp, 0o644)
        for tmp, path in ready:
            os.replace(tmp, path)
    finally:
        for tmp, _ in ready:
            if os.path.exists(tmp):
                os.unlink(tmp)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("story", type=Path)
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    ap.add_argument("--board", type=Path, help="write the shot list as a Markdown table")
    ap.add_argument("--voiceover", type=Path, help="write the narration, one section a scene")
    ap.add_argument("--takes", type=Path, metavar="DIR", help="write DIR/<speaker>/<number>-<line>.txt, only what is spoken")
    ap.add_argument("--words", type=Path, help="write the words alone, for the blind test")
    a = ap.parse_args()
    try:
        story = json.loads(a.story.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"cannot read {a.story}: {e}", file=sys.stderr)
        return 2
    r = check(story, a.story.resolve().parent)
    asked = [p for p in (a.board, a.voiceover, a.takes, a.words) if p]
    problem = ""
    if asked and not r.errors:
        files: dict[Path, str] = {}
        if a.board:
            files[a.board] = board(story)
        if a.voiceover:
            files[a.voiceover] = voiceover(story)
        if a.words:
            files[a.words] = "\n".join(ln["text"] for ln in spoken(story)) + "\n"
            files[a.words.with_suffix(".manifest.json")] = manifest(story, [(a.words.name, ln) for ln in spoken(story)])
        if a.takes:
            named = [(f"{ln['speaker']}/{n:03d}-{ln['id']}.txt", ln) for n, ln in enumerate(spoken(story), 1)]
            files |= {a.takes / f: ln["text"] + "\n" for f, ln in named}
            files[a.takes / "manifest.json"] = manifest(story, named)
        places = [p.resolve() for p in asked]
        if a.words:
            places.append(a.words.with_suffix(".manifest.json").resolve())
        if a.story.resolve() in places or len(set(places)) != len(places):
            problem = "each output needs its own path, and none may be the story file"
        elif a.takes and a.takes.exists() and (not a.takes.is_dir() or any(a.takes.iterdir())):
            problem = f"{a.takes} already has something in it; give --takes a new folder, so old lines can't be mixed in"
        else:
            try:
                write_all(files)
            except OSError as e:
                problem = str(e)
    if a.json:
        print(json.dumps({"errors": r.errors, "warnings": r.warnings, "notes": r.notes, **r.facts}, indent=2, ensure_ascii=False))
    else:
        print(text_report(r))
    if r.errors and asked:
        print("No files were written, because of the errors above.", file=sys.stderr)
    if problem:
        print(f"No files were written: {problem}", file=sys.stderr)
        return 2
    return 1 if r.errors else 0


if __name__ == "__main__":
    sys.exit(main())
