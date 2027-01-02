"""توقيت جمل السكربت على التسجيل من وقفاته (بدون خدمة مدفوعة)."""
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
W = ROOT / "output/region"
text = (W / "script.md").read_text(encoding="utf-8")
# الفقرة والكلمة المطلوب حذفهما موجودتان في التسجيل، فنبقيهما في المطابقة
phr = []
for line in text.splitlines():
    line = line.strip()
    if not line or line.startswith("# "):
        continue
    if line.startswith("## "):
        t = line[3:]
        if t[0].isdigit():
            n = ["الأول", "التاني", "التالت", "الرابع", "الخامس", "السادس"][int(t[0]) - 1]
            phr.append(f"الفصل {n}: {t[3:]}.")
        continue
    phr += [p.strip() for p in re.split(r"(?<=[.؟!،:…])\s+", line) if p.strip()]
def weight(s):
    s = s.replace("1916", "ألف وتسعمية وستطعش").replace("1990", "ألف وتسعمية وتسعين").replace("2003", "ألفين وتلاتة").replace("2011", "ألفين وحدعش")
    s = s.replace("2024", "ألفين وأربعة وعشرين").replace("2023", "ألفين وتلاتة وعشرين").replace("2026", "ألفين وستة وعشرين").replace("700", "سبعمية")
    for a, b in (("48", "تمانية وأربعين"), ("56", "ستة وخمسين"), ("67", "سبعة وستين"), ("73", "تلاتة وسبعين"), ("79", "تسعة وسبعين"), ("15", "خمستعش")):
        s = re.sub(rf"(?<!\d){a}(?!\d)", b, s)
    return len(re.sub(r"[^\w]", "", s)) + 1
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(W / "voice_full.mp3"), "-af", "silencedetect=noise=-35dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(W / "voice_full.mp3")], capture_output=True, text=True).stdout)
sil = [(a, b) for a, b in zip(st, en) if a > 0.2 and b < dur - 0.1]
spoken = dur - sum(b - a for a, b in sil)
def before(t):  # زمن الكلام قبل t
    return t - sum(min(b, t) - a for a, b in sil if a < t)
total = sum(map(weight, phr)); cum = 0; target = []
for p in phr[:-1]:
    cum += weight(p); target.append(spoken * cum / total)
n, m = len(target), len(sil)
pos = [before(a) for a, _ in sil]
INF = 1e18
def cost(i, j):
    d = sil[j][1] - sil[j][0]
    ends = phr[i][-1]
    bonus = min(d, 1.0) * (9 if ends in ".؟!" else 3)
    return (pos[j] - target[i]) ** 2 - bonus
best = [[INF] * m for _ in range(n)]; back = [[-1] * m for _ in range(n)]
for j in range(m):
    best[0][j] = cost(0, j)
for i in range(1, n):
    run, arg = INF, -1
    for j in range(m):
        if j and best[i - 1][j - 1] < run:
            run, arg = best[i - 1][j - 1], j - 1
        if arg >= 0:
            best[i][j] = run + cost(i, j); back[i][j] = arg
j = min(range(m), key=lambda k: best[n - 1][k]); pick = [0] * n
for i in range(n - 1, -1, -1):
    pick[i] = j; j = back[i][j]
starts = [0.0] + [sil[k][1] for k in pick]; ends = [sil[k][0] for k in pick] + [dur]
out = [[round(a, 3), round(b, 3), p] for a, b, p in zip(starts, ends, phr)]
(W / "phrases.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
for i, (a, b, p) in enumerate(out):
    print(i, a, b, round(len(p) and weight(p) / max(b - a, .05), 1), p)
