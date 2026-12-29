"""عينة أسلوب «الكرة الأرضية» (10 ثوانٍ): python3 src/globe/build.py
الصوت مقتطع من فيديو كوبا، وصور الأرض من NASA Blue Marble (output/demo/dl)."""
import base64, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode")); sys.path.insert(0, str(ROOT / "src" / "cuba"))
from common import run
import audio, maps

W = ROOT / "output" / "demo"
TOTAL = 10.0
bare = lambda s: re.sub(r"[\u064B-\u0652\u0670]", "", s)
words = [w for w in json.loads((ROOT / "output/cuba/voice.words.json").read_text(encoding="utf-8")) if w["end"] < 9.5]
chunk = n = 0
for w in words:
    w["text"] = bare(w["text"]); w["chunk"] = chunk; n += 1
    if w["text"][-1] in ".؟:!،" or n >= 4:
        chunk += 1; n = 0
atlas = json.loads((ROOT / "output/cuba/atlas/package/countries-10m.json").read_text())
shapes = {}
for name, rs in maps.rings(atlas):
    if name == "Cuba":
        shapes["cuba"] = sorted(rs, key=len, reverse=True)[:1]  # الجزيرة الكبرى
    if name == "United States of America":
        shapes["usa"] = sorted(rs, key=len, reverse=True)[:1]  # البر الرئيسي
data = lambda p: "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()
(W / "spec.json").write_text(json.dumps({"words": words, "shapes": shapes, "world": data(W / "dl/world.jpg"),
                                          "carib": data(W / "dl/carib.jpg")}), encoding="utf-8")
js = """
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const d=JSON.parse(fs.readFileSync(process.argv[1]));const out=process.argv[2];fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const n=+process.argv[4];let next=0;
async function work(){const p=await b.newPage({viewport:{width:1080,height:1920}});const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('file://'+process.argv[3]);await p.evaluate(()=>document.fonts.load('700 40px T'));await p.evaluate(d=>init(d),d);
for(let i=next++;i<n;i=next++){await p.evaluate(t=>render(t),i/30);await p.screenshot({path:path.join(out,String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:92});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
"""
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / "frames"), str(ROOT / "src/globe/scene.html"), str(int(TOTAL * 30))], check=True)
events = [(0.05, "impact"), (0.9, "whoosh"), (1.5, "pop"), (1.9, "whoosh"), (3.5, "whoosh"), (3.8, "whoosh"),
          (4.6, "impact"), (5.6, "whoosh"), (6.9, "pop"), (8.4, "impact"), (8.9, "whoosh")]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-i", str(ROOT / "output/cuba/voice.mp3"), "-t", "9.5", str(W / "voice.wav")])
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.wav"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]null[v];" + audio.mix_filter([1], 2, 3, 1.2, TOTAL), "-map", "[v]", "-map", "[a]", "-t", str(TOTAL),
     "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
     "-ar", "48000", "-movflags", "+faststart", str(W / "globe-demo.mp4")])
print("جاهز")
