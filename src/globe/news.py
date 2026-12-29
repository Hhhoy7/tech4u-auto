"""كوبا الجزء الثاني بأسلوب الكرة الأرضية: python3 src/globe/news.py
الصوت وتوقيت الكلمات في output/cuba2، وصور الأرض من NASA Blue Marble (output/demo/dl)."""
import base64, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode")); sys.path.insert(0, str(ROOT / "src" / "cuba"))
from common import run, duration
import audio, maps

W = ROOT / "output" / "cuba2"
DL = ROOT / "output/demo/dl"
bare = lambda s: re.sub(r"[\u064B-\u0652\u0670]", "", s)
words = json.loads((W / "voice.words.json").read_text(encoding="utf-8"))
TOTAL = duration(W / "voice.mp3") + 1.2
for w in words:
    w["text"] = bare(w["text"])
# بداية كل سطر من النص (بترتيب أول كلمة فيه)
first = [bare(l.split()[0]) for l in (ROOT / "content/extra/cuba-part2.md").read_text(encoding="utf-8").split("## المصادر")[0].splitlines()[1:] if l.strip()]
lines = []; k = 0
for w in words:
    if k < len(first) and w["text"].startswith(first[k]) and (not lines or w["start"] > lines[-1] + 1):
        lines.append(max(0, w["start"] - .15)); k += 1
assert len(lines) == len(first), (len(lines), first[len(lines)])
lines[0] = 0
chunk = n = 0
for w in words:
    w["chunk"] = chunk; n += 1
    if w["text"][-1] in ".؟:!،" or n >= 4:
        chunk += 1; n = 0
atlas = json.loads((ROOT / "output/cuba/atlas/package/countries-10m.json").read_text())
NAMES = {"Cuba": "cuba", "United States of America": "usa", "Russia": "russia", "China": "china",
         "France": "france", "United Kingdom": "uk", "Colombia": "colombia"}
shapes = {NAMES[n]: sorted(rs, key=len, reverse=True)[:1] for n, rs in maps.rings(atlas) if n in NAMES}
assert len(shapes) == len(NAMES), shapes.keys()
data = lambda p: "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()
textures = [{"src": data(DL / f), "box": box} for f, box in (("world.jpg", [-180, -90, 180, 90]), ("carib.jpg", [-92, 14, -68, 32]),
                                                             ("americas.jpg", [-96, -8, -60, 48]), ("europe.jpg", [-16, 32, 24, 64]))]
(W / "spec.json").write_text(json.dumps({"words": words, "shapes": shapes, "lines": lines, "total": TOTAL, "textures": textures}), encoding="utf-8")
js = """
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const d=JSON.parse(fs.readFileSync(process.argv[1]));const out=process.argv[2];fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const n=+process.argv[4];let next=0;
async function work(){const p=await b.newPage({viewport:{width:1080,height:1920}});const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('file://'+process.argv[3]);await p.evaluate(()=>document.fonts.load('700 40px T'));await p.evaluate(d=>init(d),d);
for(let i=next++;i<n;i=next++){await p.evaluate(t=>render(t),i/30);await p.screenshot({path:path.join(out,String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:92});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
"""
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / "frames"), str(ROOT / "src/globe/news.html"), str(int(TOTAL * 30) + 1)], check=True)
events = [(s, "whoosh") for s in lines] + [(s + 1.0, "pop") for s in lines]
events += [(w["start"], "impact") for w in words if w["text"].startswith(("ليست", "انتهاك", "قطعت", "برأيك"))]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.mp3"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]null[v];" + audio.mix_filter([1], 2, 3, 1.2, TOTAL), "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}",
     "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
     "-ar", "48000", "-movflags", "+faststart", str(W / "cuba2.mp4")])
print("جاهز")
