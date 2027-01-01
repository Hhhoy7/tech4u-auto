"""«جوالي رجع»: python3 src/imei/build.py [ثوانٍ,للمعاينة]"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode"))
from common import run
import audio

W = ROOT / "output/imei"
TOTAL = 36.8
SUBS = [(0.08, 2.75, "رجع! جوالي المقفول رجع اشتغل!"), (2.8, 5.45, "شو سويت؟ بس شغّلت وضع الطيران…"), (5.48, 7.55, "وطفّيته. جرّبها هلّق!"),
        (7.6, 11.5, "بس انتبه! قبل ما تفرح: لا تحط شرايح بالمدخلين."), (11.56, 15.15, "كل مدخل إله رقم IMEI، وعدّاد لحاله."),
        (15.2, 18.6, "شغّل واحد، وخلّي التاني لبعد ما يخلص الأول."), (18.64, 21.1, "ورجوع الشبكة مو يعني إنه تسجّل."),
        (21.16, 24.58, "المدة حوالي ١٢٠ يوم، وبعدها بيقفل."), (24.6, 28.75, "ما رجع؟ طفّيه وشغّله، أو أعد تعيين إعدادات الشبكة."),
        (28.8, 31.95, "وأوعى حدا يضحك عليك ويغيّرلك رقم الجهاز!"), (31.99, 35.6, "اكتبلي: جوالك رجع… ولا لسّا؟")]

def stamp(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
(W / "imei.srt").write_text("".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n" for i, (a, b, s) in enumerate(SUBS, 1)), encoding="utf-8")
(W / "spec.json").write_text(json.dumps({"total": TOTAL, "subs": SUBS}), encoding="utf-8")
js = """
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const d=JSON.parse(fs.readFileSync(process.argv[1]));const out=process.argv[2];fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files']});const n=+process.argv[4];let next=0;const only=process.argv[5]?process.argv[5].split(',').map(x=>Math.round(x*30)):null;
async function work(){const p=await b.newPage({viewport:{width:1080,height:1920}});const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('file://'+process.argv[3]);await p.evaluate(d=>init(d),d);
for(let i=next++;i<(only?only.length:n);i=next++){await p.evaluate(t=>render(t),(only?only[i]:i)/30);await p.screenshot({path:path.join(out,String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:92});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
"""
stills = sys.argv[1] if len(sys.argv) > 1 else None
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / ("stills" if stills else "frames")), str(ROOT / "src/imei/scene.html"),
                str(int(TOTAL * 30))] + ([stills] if stills else []), check=True)
if stills:
    sys.exit()
events = [(t, "pop") for t in (1.9, 4.1, 4.7, 5.6, 6.5, 8.6, 8.9, 12.75, 13.1, 13.95, 17.0, 19.65, 20.3, 21.95, 25.45, 26.8, 33.3, 34.1, 34.7)]
events += [(t, "impact") for t in (0.1, 7.6, 10.1, 23.7, 30.3)] + [(t, "whoosh") for t in (3.8, 7.5, 11.5, 18.6, 24.6, 28.75, 31.9)]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.mp3"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];" + audio.mix_filter([1], 2, 3, 3.0, TOTAL),
     "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", str(W / "imei.mp4")])
print("جاهز")
