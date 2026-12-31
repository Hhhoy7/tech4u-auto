"""سوريا ماركت: python3 src/market2/build.py [ثوانٍ,للمعاينة]"""
import array, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode"))
from common import run
import audio

W = ROOT / "output/market2"
TOTAL = 37.8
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
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / ("stills" if stills else "frames")), str(ROOT / "src/market2/scene.html"),
                str(int(TOTAL * 30))] + ([stills] if stills else []), check=True)
if stills:
    sys.exit()
events = [(t, "pop") for t in (0.6, 9.2, 10.75, 12.5, 13.6, 14.0, 14.5, 15.0, 31.8, 32.4, 32.9, 33.7, 45.2)]
events += [(t, "impact") for t in (8.0, 42.9)] + [(t, "whoosh") for t in (6.9, 17.6, 18.3, 23.5, 28.5, 30.2, 31.6, 34.4, 37.6, 41.8)]
A = [[0, 0], [1.2, 1.2], [7.5, 7.5], [7.8, 9.0], [14.1, 15.3], [14.3, 17.9], [23.15, 26.85], [23.2, 29.0], [25.2, 31.65], [26.5, 34.3], [26.7, 34.7], [27.8, 37.6], [27.9, 38.6], [35.4, 46.1], [37.8, 48.5]]
def new(o):
    for (a, b_), (c, d) in zip(A, A[1:]):
        if o <= d:
            return a + (o - b_) * (c - a) / (d - b_)
    return TOTAL
events = [(new(t), k) for t, k in events]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.mp3"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];" + audio.mix_filter([1], 2, 3, 3.0, TOTAL),
     "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", str(W / "market.mp4")])
print("جاهز")
