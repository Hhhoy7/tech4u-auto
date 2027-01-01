"""إعلان «مين قال رصيد؟»: python3 src/rasid/build.py [ثوانٍ,للمعاينة]"""
import array, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode"))
from common import run
import audio

W = ROOT / "output/rasid"
TOTAL = 46.0
# (الملف، من، إلى، موضعه في الفيديو) — كل مقطع متصل بلا تسريع
VOICE = [("nar", 0, 1.2, 0.0), ("a", 0, 1.42, 1.1), ("b", 0, 1.1, 2.55), ("c", 0, 1.65, 3.85),
         ("nar", 1.38, 4.2, 5.55), ("nar", 4.26, 9.48, 8.45), ("nar", 9.6, 15.52, 13.75), ("nar", 15.62, 23.0, 19.8),
         ("nar", 23.03, 28.58, 27.3), ("nar", 28.65, 33.3, 33.0), ("nar", 33.42, 38.11, 37.8)]
inputs, parts = [], []
for i, (f, a, b, at) in enumerate(VOICE):
    inputs += ["-i", str(W / f"{f}.mp3")]
    ms = int(at * 1000)
    parts.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono,"
                 f"loudnorm=I=-16:TP=-2,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={b - a - 0.05:.2f}:d=0.05,adelay={ms}[v{i}]")
run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(VOICE))) +
     f"amix=inputs={len(VOICE)}:normalize=0:duration=longest,apad,atrim=0:{TOTAL}[a]", "-map", "[a]", str(W / "voice.wav")])

# الترجمة: (بداية، نهاية، نص)
SUBS = [(0.1, 1.08, "مين قال رصيد؟"), (1.15, 2.52, "أنا! للّعبة!"), (2.6, 3.7, "وأنا لخطّي!"), (3.9, 5.5, "طيب، والدردشة؟"),
        (5.7, 7.1, "كلّكن بمحلّ واحد…"), (7.15, 8.35, "سوريا ماركت!")]
def seg(src_start, place, rows):
    return [(round(a - src_start + place, 2), round(b - src_start + place, 2), s) for a, b, s in rows]
SUBS += seg(4.26, 8.45, [(4.3, 5.85, "فاتح روم مع رفقاتك؟"), (5.9, 8.15, "اشحن كوينز سول تشيل أو تاكا لايف،"), (8.18, 9.48, "وابعت هديّتك عالهوا.")])
SUBS += seg(9.6, 13.75, [(9.62, 10.95, "والسكواد ناطرك؟"), (10.98, 13.25, "شدّات ببجي أو جواهر فري فاير…"), (13.28, 15.52, "اختار لعبتك والباقة اللي بدّك ياها.")])
SUBS += seg(15.62, 19.8, [(15.66, 17.72, "وعندك فكرة بدّك تحوّلها لشغل؟"), (17.76, 20.28, "اختار اشتراكك بأدوات الذكاء الاصطناعي،"), (20.3, 23.0, "متل شات جي بي تي، جيميناي، أو كلود.")])
SUBS += seg(23.03, 27.3, [(23.08, 24.8, "ولخطّك؟ عبّي رصيدك،"), (24.82, 26.9, "وتصفّح كمان البطاقات الرقمية،"), (26.94, 28.58, "متل ريزر غولد وستيم.")])
SUBS += seg(28.65, 33.0, [(28.7, 30.98, "افتح سوريا ماركت، دوّر عالخدمة،"), (31.04, 33.3, "اختار الباقة، واضغط اطلب الآن.")])
SUBS += seg(33.42, 37.8, [(33.55, 35.7, "للّعبة، للخطّ، وللدردشة…"), (35.76, 36.75, "سوريا ماركت."), (36.77, 38.11, "شو بدّك تشحن اليوم؟")])

def stamp(x):
    h, x = divmod(x, 3600); m, s = divmod(x, 60)
    return f"{int(h):02}:{int(m):02}:{int(s):02},{int(round((s % 1) * 1000)) % 1000:03}"
(W / "rasid.srt").write_text("".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n" for i, (a, b, s) in enumerate(SUBS, 1)), encoding="utf-8")

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(W / "voice.wav"), "-ac", "1", "-ar", "3000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
pcm = array.array("h", raw)
amp = [max((abs(v) for v in pcm[i:i + 100]), default=0) for i in range(0, len(pcm), 100)]
(W / "spec.json").write_text(json.dumps({"total": TOTAL, "subs": SUBS, "amp": [a / max(amp) for a in amp]}), encoding="utf-8")
js = """
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const d=JSON.parse(fs.readFileSync(process.argv[1]));const out=process.argv[2];fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files']});const n=+process.argv[4];let next=0;const only=process.argv[5]?process.argv[5].split(',').map(x=>Math.round(x*30)):null;
async function work(){const p=await b.newPage({viewport:{width:1080,height:1920}});const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('file://'+process.argv[3]);await p.evaluate(d=>init(d),d);
for(let i=next++;i<(only?only.length:n);i=next++){const f=only?only[i]:i;await p.evaluate(t=>render(t),f/30);await p.screenshot({path:path.join(out,String(only?i:f).padStart(5,'0')+'.jpg'),type:'jpeg',quality:92});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
"""
stills = sys.argv[1] if len(sys.argv) > 1 else None
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / ("stills" if stills else "frames")), str(ROOT / "src/rasid/scene.html"),
                str(int(TOTAL * 30))] + ([stills] if stills else []), check=True)
if stills:
    sys.exit()
# مؤثرات فقط، بلا موسيقى
events = [(t, "pop") for t in (1.15, 2.6, 3.4, 3.5, 10.5, 11.4, 13.05, 14.9, 16.0, 24.72, 25.72, 26.48, 30.0, 31.9, 33.4, 35.9, 37.95, 38.58, 39.1)]
events += [(t, "impact") for t in (7.15, 41.5)] + [(t, "whoosh") for t in (0.9, 3.85, 5.55, 8.5, 13.75, 17.4, 19.8, 27.3, 29.85, 33.0, 36.35)]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.wav"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];" + audio.mix_filter([1], 2, 3, 0.0, TOTAL),
     "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", str(W / "rasid.mp4")])
print("جاهز")
