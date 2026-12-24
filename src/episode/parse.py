"""يقرأ جدول المشاهد من ملف حلقة (content/episodes/*.md) ويحوّله إلى قائمة مشاهد."""
import re
from pathlib import Path

SECTION = re.compile(r"^### (\d\d:\d\d) — (.+)$")
EMOJI = re.compile("[\u2300-\u27bf\ufe0f\U0001f000-\U0001faff]")


def parse(path):
    scenes, section, sec_no = [], None, 0
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = SECTION.match(line)
        if m:
            section, sec_no = m.group(2).strip(), sec_no + 1
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if section and line.startswith("|") and len(cells) == 7 and cells[0].isdigit():
            n, _, text, desc, kind, query, screen = cells
            screen = EMOJI.sub("", screen).strip()
            scenes.append({"n": int(n), "section": section, "sec": sec_no, "text": text,
                           "desc": desc, "kind": kind, "query": query,
                           "screen": "" if screen == "—" else screen})
    if [s["n"] for s in scenes] != list(range(1, len(scenes) + 1)):
        raise ValueError("أرقام المشاهد غير متسلسلة")
    return scenes
