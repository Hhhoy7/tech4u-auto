"""فيديو التصوير الشخصي: python3 src/me/matte.py ثم python3 src/me/build.py"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode"))
from common import run
import audio

W = ROOT / "output/me"
spec = json.loads((W / "spec.json").read_text(encoding="utf-8"))
spec["frames"] = len(list((W / "cut").glob("*.webp")))
TOTAL, L, words = spec["total"], spec["lines"], spec["words"]
(W / "spec.json").write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
# صوت التصوير نفسه: تنظيف خفيف ورفع المستوى
run(["ffmpeg", "-y", "-i", str(W / "clip.mp4"), "-vn", "-af",
     "highpass=f=85,afftdn=nf=-30,acompressor=threshold=-24dB:ratio=3:attack=8:release=160,loudnorm=I=-16:TP=-1.5:LRA=8", "-ar", "48000", str(W / "voice.wav")])
js = """
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const d=JSON.parse(fs.readFileSync(process.argv[1]));const out=process.argv[2];fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files']});const n=+process.argv[4];let next=0;
async function work(){const p=await b.newPage({viewport:{width:1080,height:1920}});const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('file://'+process.argv[3]);await p.evaluate(()=>document.fonts.load('700 40px T'));await p.evaluate(d=>init(d),d);
for(let i=next++;i<n;i=next++){await p.evaluate(t=>render(t),i/30);await p.screenshot({path:path.join(out,String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:92});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
"""
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / "frames"), str(ROOT / "src/me/scene.html"), str(int(TOTAL * 30))], check=True)
events = [(s, "whoosh") for s in L[1:]] + [(w["start"], "pop") for w in words if w["text"].startswith(("الجوال", "وجهك", "إشعارات", "رسائل", "مقاطع", "اشرب", "وافتح", "وصلِّ"))]
events += [(w["start"], "impact") for w in words if w["text"].startswith(("تحدي", "نص", "عشرة", "بدون"))]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.wav"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];" + audio.mix_filter([1], 2, 3, 3.0, TOTAL),
     "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", str(W / "me.mp4")])
print("جاهز")
