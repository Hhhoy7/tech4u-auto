"""إعلان خدمة صناعة الفيديو: python3 src/promo/build.py
يتوقع output/promo/voice.mp3 ولقطات output/promo/c/0..5/NNN.jpg (مقتطعة من فيديوهاتنا السابقة)."""
import array, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode"))
from common import run
import audio

W = ROOT / "output/promo"
TOTAL = 17.6
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(W / "voice.mp3"), "-ac", "1", "-ar", "3000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
pcm = array.array("h", raw)
amp = [max((abs(v) for v in pcm[i:i + 100]), default=0) for i in range(0, len(pcm), 100)]
(W / "spec.json").write_text(json.dumps({"total": TOTAL, "amp": [a / max(amp) for a in amp]}), encoding="utf-8")
js = """
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const d=JSON.parse(fs.readFileSync(process.argv[1]));const out=process.argv[2];fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files']});const n=+process.argv[4];let next=0;const only=process.argv[5]?process.argv[5].split(',').map(x=>Math.round(x*30)):null;
async function work(){const p=await b.newPage({viewport:{width:1080,height:1920}});const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('file://'+process.argv[3]);await p.evaluate(()=>document.fonts.load('700 40px T'));await p.evaluate(d=>init(d),d);
for(let i=next++;i<(only?only.length:n);i=next++){const f=only?only[i]:i;await p.evaluate(t=>render(t),f/30);await p.screenshot({path:path.join(out,String(only?i:f).padStart(5,'0')+'.jpg'),type:'jpeg',quality:92});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
"""
stills = sys.argv[1] if len(sys.argv) > 1 else None
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / ("stills" if stills else "frames")), str(ROOT / "src/promo/scene.html"),
                str(int(TOTAL * 30))] + ([stills] if stills else []), check=True)
if stills:
    sys.exit()
events = [(t, "whoosh") for t in (1.66, 2.56, 3.36, 4.24, 4.8, 5.52, 6.24, 7.72, 8.4, 9.12, 10.24, 12.6)]
events += [(t, "impact") for t in (0.62, 6.8, 11.62, 14.55)] + [(t, "pop") for t in (0.12, 11.3, 12.95, 13.45)]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.mp3"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];" + audio.mix_filter([1], 2, 3, 3.0, TOTAL),
     "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", str(W / "promo.mp4")])
print("جاهز")
