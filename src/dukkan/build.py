"""python3 src/dukkan/build.py [ثوانٍ,للمعاينة]"""
import json, subprocess, sys, wave, math, struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode"))
from common import run
import audio

W = ROOT / "output/dukkan"
TOTAL = 44.0
# مقاطع الصوت: (من، إلى، موضعه في الفيديو) — بلا تسريع
VOICE = [(0.0, 1.56, 0.0), (1.76, 4.8, 3.0), (4.82, 10.36, 6.3), (10.42, 16.38, 12.1), (16.38, 23.6, 18.3),
         (23.6, 29.26, 25.8), (29.26, 36.14, 31.7), (36.15, 39.72, 38.9)]
parts = [f"[0:a]asplit={len(VOICE)}" + "".join(f"[s{i}]" for i in range(len(VOICE)))]
for i, (a, b, at) in enumerate(VOICE):
    parts.append(f"[s{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b - a - 0.03:.2f}:d=0.03,adelay={int(at * 1000)}:all=1[v{i}]")
run(["ffmpeg", "-y", "-i", str(W / "voice_raw.mp3"), "-filter_complex", ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(VOICE)))
     + f"amix=inputs={len(VOICE)}:normalize=0:duration=longest,aresample=48000,apad,atrim=0:{TOTAL}[a]", "-map", "[a]", str(W / "voice.wav")])

def seg(i, rows):
    a, _, at = VOICE[i]
    return [(round(x - a + at, 2), round(y - a + at, 2), s) for x, y, s in rows]
SUBS = (seg(1, [(1.84, 4.75, "سوق كامل! أهلا فيك بسوريا ماركت.")]) +
        seg(2, [(4.85, 6.15, "جاي تشحن لعبتك؟"), (6.3, 7.9, "هون بتلاقي شدّات ببجي،"), (7.95, 9.3, "وجواهر فري فاير."), (9.4, 10.3, "شو بتختار؟")]) +
        seg(3, [(10.45, 12.45, "وإذا سهرتك بالروم مع رفقاتك،"), (12.52, 14.93, "اشحن كوينز سول تشيل أو تاكا لايف،"), (14.95, 16.36, "وفاجئهن بهديّة.")]) +
        seg(4, [(16.4, 18.52, "وعندك فكرة لشغلك أو دراستك؟"), (18.55, 20.77, "اختار من اشتراكات الذكاء الاصطناعي،"), (20.8, 23.58, "متل شات جي بي تي، جيميناي، وكلود.")]) +
        seg(5, [(23.62, 25.9, "بدّك تعبّي رصيد خطّك؟ من هون."), (25.92, 27.15, "وبالمحلّ اللي جنبه،"), (27.18, 29.24, "بطاقات ريزر غولد وستيم.")]) +
        seg(6, [(29.28, 30.62, "وين عنوان هالسوق؟"), (30.66, 33.28, "افتح موبايلك… وفوت على سوريا ماركت."), (33.3, 36.12, "اختار خدمتك، حدّد الباقة، واطلبها.")]) +
        seg(7, [(36.16, 37.18, "سوريا ماركت…"), (38.8, 39.72, "جرّبه هلّق!")]))

def stamp(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
full = [(0.08, 1.45, "شو بيساع هالدكّان؟")] + SUBS
full.insert(-1, (round(37.2 - 36.15 + 38.9, 2), round(38.76 - 36.15 + 38.9, 2), "سوق كامل بجيبك."))
(W / "dukkan.srt").write_text("".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n" for i, (a, b, s) in enumerate(full, 1)), encoding="utf-8")
(W / "spec.json").write_text(json.dumps({"subs": SUBS}), encoding="utf-8")

js = """
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [root,spec,out,n,only]=process.argv.slice(1);const d=JSON.parse(fs.readFileSync(spec));
const T={'.js':'text/javascript','.html':'text/html','.png':'image/png','.ttf':'font/ttf'};
const s=http.createServer((q,r)=>{const f=path.join(root,path.normalize(decodeURIComponent(q.url.split('?')[0])));fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});r.end(b)})});
s.listen(0,'127.0.0.1',async()=>{fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-proxy-server']});
const list=only?only.split(',').map(x=>Math.round(x*30)):null;let next=0;
async function work(){const p=await b.newPage({viewport:{width:1080,height:1920}});p.setDefaultTimeout(120000);const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto(`http://127.0.0.1:${s.address().port}/src/dukkan/scene.html`);await p.evaluate(d=>setup(d),d);
for(let i=next++;i<(list?list.length:+n);i=next++){await p.evaluate(t=>render(t),(list?list[i]:i)/30);await p.screenshot({path:path.join(out,String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:92});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close();s.close()}); process.on('unhandledRejection',e=>{console.error(e);process.exit(1)});
"""
stills = sys.argv[1] if len(sys.argv) > 1 else ""
subprocess.run(["node", "-e", js, str(ROOT), str(W / "spec.json"), str(W / ("stills" if stills else "frames")), str(int(TOTAL * 30)), stills], check=True)
if stills:
    sys.exit()

# طرقتان (بلا موسيقى)، ثم مؤثرات؛ وفي الختام الطرقتان نغمتين
SR = 48000
def tone(path, events):
    buf = [0.0] * int(TOTAL * SR)
    for t, freqs, decay, gain, length in events:
        for i in range(int(length * SR)):
            j = int(t * SR) + i
            if j >= len(buf):
                break
            env = math.exp(-i / (decay * SR)) * min(1, i / 90)
            buf[j] += gain * env * sum(math.sin(2 * math.pi * f * i / SR) for f in freqs) / len(freqs)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(struct.pack(f"<{len(buf)}h", *(int(max(-1, min(1, v)) * 32000) for v in buf)))
knock = [(t, (140, 233, 410), 0.035, 0.9, 0.25) for t in (0.69, 1.07)]
ring = [(t, (880, 1108), 0.25, 0.22, 0.35) for t in (25.95, 26.45)]
end = [(42.75, (392, 784), 0.22, 0.5, 0.6), (43.12, (330, 660), 0.3, 0.5, 0.8)]
tone(W / "tones.wav", knock + ring + end)
events = [(t, "whoosh") for t in (1.45, 6.4, 12.1, 18.4, 25.6, 29.4, 31.8, 33.1, 39.0)]
events += [(t, "impact") for t in (1.4, 3.0)] + [(t, "pop") for t in (8.9, 10.05, 13.4, 15.1, 15.95, 21.1, 23.0, 23.95, 24.65, 29.85, 30.55, 36.15, 37.3, 40.4)]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
fmt = "aresample=48000,aformat=channel_layouts=stereo"
fc = ("[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];"
      f"[1:a]{fmt},loudnorm=I=-16:TP=-2,aresample=48000[vo];[2:a]{fmt},volume=0.5[sf];[3:a]{fmt},volume=0.8[tn];[4:a]{fmt},volume=0.22,atrim=0:{TOTAL}[am];"
      f"[vo][sf][tn][am]amix=inputs=4:normalize=0:duration=longest,atrim=0:{TOTAL},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.wav"), "-i", str(W / "sfx.wav"),
     "-i", str(W / "tones.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"), "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
     "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-colorspace", "bt709", "-color_primaries", "bt709",
     "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(W / "dukkan.mp4")])
print("جاهز")
