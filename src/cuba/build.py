"""فيديو «الضربة على كوبا»: python3 src/cuba/build.py
كل عبارة لها مشهدها. الصور في output/cuba/img (تعبيرية مولّدة، وصور ناسا حقيقية)، والخرائط في output/cuba/atlas."""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode")); sys.path.insert(0, str(Path(__file__).parent))
from common import run, duration
import audio, maps

W = ROOT / "output" / "cuba"
# (الكلمة التي يبدأ عندها المشهد، الصورة، الرسم)
SHOTS = [(None, "f35", "title"), ("طائرات", "f35", "planes"), ("تقصف", "harbor", "target"), ("لكن", "space", "ask"),
         ("ابق", "space", "tease"), ("فجر", "harbor", "date"), ("وعند", "harbor", "clock"), ("الرئيس", "whitehouse", "trump"),
         ("دمرت", "harbor", "destroyed"), ("وقال", "f35", "bombs"), ("ومسؤولون", "pentagon", "officials"),
         ("أربعة", "pentagon", "stores"), ("البيت", "whitehouse", "says"), ("تسعين", "", "near"), ("خطر", "", "threat"),
         ("لكن", "space2", "ap"), ("لم", "space2", "doubt"), ("الرئيس", "cubaflag", "cubapres"), ("لم", "cubaflag", "quote"),
         ("وقال", "harbor", "injured"), ("ووصف", "cubaflag", "unjust"), ("ورفع", "cubaflag", "ready"),
         ("وأمريكا", "airliner", "flights"), ("وفي", "capitol", "congress"), ("أين", "capitol", "approval"),
         ("والعالم", "", "world"), ("بينما", "", "florida"), ("والخلفية", "havana", "background"),
         ("وحصار", "", "blockade"), ("وأزمة", "havana", "blackout"), ("وترامب", "whitehouse", "warn"), ("حتى", "space", "vote")]
NOTE = {"space": "صورة حقيقية: ناسا (أرشيفية)", "space2": "صورة حقيقية: ناسا (أرشيفية)"}
bare = lambda s: re.sub(r"[\u064B-\u0652\u0670]", "", s)

lines = [l for l in (ROOT / "content/extra/cuba-strike.md").read_text(encoding="utf-8").split("## المصادر")[0].splitlines()[1:] if l.strip()]
silent = not (W / "voice.mp3").exists()
if silent:
    t, est = 0.1, []
    for tok in " ".join(lines).split():
        d = 0.16 + 0.055 * len(bare(tok)); est.append({"text": tok, "start": t, "end": t + d})
        t += d + (0.3 if tok[-1] in ".؟!" else 0.05)
    (W / "voice.words.json").write_text(json.dumps(est, ensure_ascii=False), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{t:.2f}", str(W / "silence.wav")])
voice = W / ("silence.wav" if silent else "voice.mp3")
words = json.loads((W / "voice.words.json").read_text(encoding="utf-8"))
total = duration(voice) + 1.6
starts, shot, chunk, count = [0.0], 0, 0, 0
for w in words:
    w["text"] = bare(w["text"])
    nxt = SHOTS[shot + 1][0] if shot + 1 < len(SHOTS) else None
    if nxt and w["text"].strip("«»").startswith(nxt):
        shot += 1; starts.append(max(0, w["start"] - .12))
    w["chunk"] = chunk; count += 1
    if w["text"][-1] in ".؟:!" or (w["text"][-1] in "،؛" and count >= 2) or count >= 4:
        chunk += 1; count = 0
assert len(starts) == len(SHOTS), (len(starts), SHOTS[len(starts)])
spec = [{"start": s, "n": i, "photo": p, "fx": f, "note": NOTE.get(p, "صورة تعبيرية" if p else "خريطة توضيحية")}
        for i, (s, (_, p, f)) in enumerate(zip(starts, SHOTS))]

atlas = W / "atlas" / "package"
M = {}
p, proj = maps.paths(atlas / "countries-10m.json", (-87.5, 17.5, -72, 30), (1000, 780), {"Cuba"})
M["near"] = {"paths": p, "pins": {n: proj(*c) for n, c in {"هافانا": (-82.37, 23.12), "كي ويست": (-81.78, 24.56), "فلوريدا": (-81.6, 27.6)}.items()}}
p, proj = maps.paths(atlas / "countries-110m.json", (-170, -55, 180, 80), (1080, 700), {"Cuba", "Russia", "China", "France"})
M["world"] = {"paths": p, "pins": {}}
photos = {k: (W / "img" / f"{k}.jpg").as_uri() for k in sorted({s[1] for s in SHOTS if s[1]})}
(W / "spec.json").write_text(json.dumps({"scenes": spec, "words": words, "total": total, "maps": M, "photos": photos}, ensure_ascii=False), encoding="utf-8")

js = """
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const d=JSON.parse(fs.readFileSync(process.argv[1]));const out=process.argv[2];fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files']});const n=Math.ceil(d.total*30);let next=0;
async function work(){const p=await b.newPage({viewport:{width:1080,height:1920}});const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('file://'+process.argv[3]);await p.evaluate(()=>document.fonts.load('700 40px T'));await p.evaluate(d=>init(d.scenes,d.words,d.total,d.maps,d.photos),d);
for(let i=next++;i<n;i=next++){await p.evaluate(t=>render(t),i/30);await p.screenshot({path:path.join(out,String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:92});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
"""
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / "frames"), str(ROOT / "src/cuba/scene.html")], check=True)

events = []
for i, s in enumerate(spec):
    events.append((s["start"], "impact" if s["fx"] in ("title", "target", "destroyed", "warn", "vote") else "whoosh"))
    events.append((s["start"] + .35, "pop"))
audio.sfx_track(events, total, W / "sfx.wav")
audio.ambience(total, W / "ambience.wav")
fc = audio.mix_filter([1], 2, 3, 1.2, total)
out = W / ("preview.mp4" if silent else "cuba.mp4")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames" / "%05d.jpg"), "-i", str(voice),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]null[v];" + fc, "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
     "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
     "-ar", "48000", "-movflags", "+faststart", str(out)])
print("جاهز", out, round(duration(out), 1))
