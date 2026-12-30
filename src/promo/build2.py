"""إعلان المونتاج (منتج أو قناة): python3 src/promo/build2.py [ثوانٍ,للمعاينة]"""
import array, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode"))
from common import run
import audio

W = ROOT / "output/promo/v2"
TOTAL = 41.0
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
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / ("stills" if stills else "frames")), str(ROOT / "src/promo/ad.html"),
                str(int(TOTAL * 30))] + ([stills] if stills else []), check=True)
if stills:
    sys.exit()
events = [(t, "whoosh") for t in (1.08, 2.05, 3.55, 8.58, 9.05, 9.5, 9.95, 11.6, 13.75, 15.18, 17.05, 19.12, 19.46, 23.2, 28.17, 29.24, 30.36, 31.68, 35.38)]
events += [(t, "impact") for t in (0.02, 7.8, 10.56, 16.12, 23.24, 37.16)] + [(t, "pop") for t in (2.35, 21.44, 22.0, 22.24, 22.48, 24.5, 26.1, 27.05, 32.88, 34.08, 37.73)]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.mp3"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];" + audio.mix_filter([1], 2, 3, 3.0, TOTAL),
     "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", str(W / "ad.mp4")])
print("جاهز")
