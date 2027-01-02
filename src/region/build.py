"""وثائقي «ليش المنطقة ما بتهدا؟» 16:9: python3 src/region/build.py [ثوانٍ,للمعاينة]"""
import difflib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src/episode")); sys.path.insert(0, str(ROOT / "src/cuba"))
from common import run
import audio, maps

W = ROOT / "output/region"
# حذف كلمة «التطرّف» وفقرة «مين بيدفع التمن» من التسجيل بطلب صاحب القناة
CUTS = [(140.86, 141.86), (185.55, 194.1)]
DUR = 224.72
TOTAL = round(DUR - sum(b - a for a, b in CUTS) + 2.5, 2)
def to_video(t):
    return t - sum(min(b, t) - a for a, b in CUTS if t > a)

keep = [(0, CUTS[0][0]), (CUTS[0][1], CUTS[1][0]), (CUTS[1][1], DUR)]
fc = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.02:.3f}:d=0.02[p{i}];" for i, (a, b) in enumerate(keep))
run(["ffmpeg", "-y", "-i", str(W / "voice_full.mp3"), "-filter_complex", fc + "[p0][p1][p2]concat=n=3:v=0:a=1[a]", "-map", "[a]", str(W / "voice.wav")])

# ترجمة من نص السكربت بتوقيت الكلمات المفرّغة
def norm(s):
    s = re.sub(r"[\u064B-\u065F]", "", s).replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"[^\w]", "", s)
heard = json.loads((W / "words.json").read_text(encoding="utf-8"))
ph = [p[2] for p in json.loads((W / "phrases.json").read_text(encoding="utf-8"))]
toks = [(i, w) for i, p in enumerate(ph) for w in p.split()]
sm = difflib.SequenceMatcher(None, [norm(w) for _, w in toks], [norm(w[2]) for w in heard], autojunk=False)
at = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        at[a + k] = (heard[b + k][0], heard[b + k][1])
known = sorted(at)
def when(i, end):
    if i in at:
        return at[i][end]
    lo = max((k for k in known if k < i), default=None); hi = min((k for k in known if k > i), default=None)
    a = at[lo][1] if lo is not None else 0; b = at[hi][0] if hi is not None else DUR
    n = (hi if hi is not None else len(toks)) - (lo if lo is not None else -1)
    return a + (b - a) * (i - (lo if lo is not None else -1) - (0 if end else 1)) / max(n - 1, 1)
subs, i = [], 0
while i < len(ph):
    text, j = ph[i], i + 1
    while j < len(ph) and len(text) + len(ph[j]) < 48 and not text.endswith((".", "؟", "!")):
        text += " " + ph[j]; j += 1
    ids = [k for k, (q, _) in enumerate(toks) if i <= q < j]
    subs.append([when(ids[0], 0), when(ids[-1], 1), text]); i = j
subs = [s for s in subs if not (s[0] >= 185.2 and s[0] < 193.9)]
subs = [[round(to_video(a), 2), round(to_video(b) + .15, 2), t.replace(" وطلع التطرّف.", "").replace("وطلع التطرّف.", "")] for a, b, t in subs]
subs = [s for s in subs if s[2].strip()]
for x, y in zip(subs, subs[1:]):
    x[1] = min(x[1], y[0])
def stamp(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
(W / "region.srt").write_text("".join(f"{n}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n" for n, (a, b, s) in enumerate(subs, 1)), encoding="utf-8")

import math
base = json.loads((W / "base.json").read_text())
def px(lon, lat):
    y = (1 - math.log(math.tan(math.pi / 4 + math.radians(max(-80, min(80, lat))) / 2)) / math.pi) / 2
    return (lon + 180) / 360 * base["n"] - base["x0"], y * base["n"] - base["y0"]
MAP = []
for name, rs in maps.rings(json.loads((ROOT / "output/cuba/atlas/package/countries-50m.json").read_text())):
    d = "".join("M" + "L".join("%.1f %.1f" % px(*pt) for pt in r) + "Z" for r in rs
                if max(x for x, _ in r) > -35 and min(x for x, _ in r) < 110 and max(x for x, _ in r) - min(x for x, _ in r) < 300)
    if d and name != "Antarctica":
        MAP.append({"name": name, "d": d})
spec = {"total": TOTAL, "subs": subs, "map": MAP, "base": base,
        "c1": CUTS[0][0], "d1": CUTS[0][1] - CUTS[0][0], "c2": CUTS[1][0], "d2": CUTS[1][1] - CUTS[1][0]}
(W / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
js = """
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const d=JSON.parse(fs.readFileSync(process.argv[1]));const out=process.argv[2];fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files']});const n=+process.argv[4];let next=0;const only=process.argv[5]?process.argv[5].split(',').map(x=>Math.round(x*30)):null;
async function work(){const p=await b.newPage({viewport:{width:1920,height:1080}});const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('file://'+process.argv[3]);await p.evaluate(d=>init(d),d);
for(let i=next++;i<(only?only.length:n);i=next++){await p.evaluate(t=>render(t),(only?only[i]:i)/30);await p.screenshot({path:path.join(out,String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:92});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
"""
stills = sys.argv[1] if len(sys.argv) > 1 else None
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / ("stills" if stills else "frames")), str(ROOT / "src/region/scene.html"),
                str(int(TOTAL * 30))] + ([stills] if stills else []), check=True)
if stills:
    sys.exit()
events = [(to_video(t), "impact") for t in (4.0, 53.16, 84.7, 138.34, 182.92, 193.9)]
events += [(to_video(t), "whoosh") for t in (10.34, 38.7, 81.5, 110.02, 131.68, 160.86, 16.48, 47.58, 59.06, 94.96, 133.86, 145.64, 174.46, 214.06)]
events += [(to_video(t), "pop") for t in (22.8, 34.9, 41.84, 63.02, 64.76, 68.54, 92.66, 104.88, 117.44, 118.16, 119.08, 159.42, 197.32, 200.8, 204.24, 206.92, 209.0)]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.wav"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];" + audio.mix_filter([1], 2, 3, 3.0, TOTAL),
     "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", str(W / "region.mp4")])
print("جاهز")
