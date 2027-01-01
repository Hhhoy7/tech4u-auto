"""«حسابك بدّه يعرف عمرك»: python3 src/yas/build.py [ثوانٍ,للمعاينة]"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode"))
from common import run
import audio

W = ROOT / "output/yas"
TOTAL = 37.0
SUBS = [(0.08, 2.15, "وقّف! إذا ساكن بتركيا،"), (2.22, 4.28, "حسابك صار بدّه يعرف عمرك."), (4.3, 5.7, "من أوّل تشرين التاني:"),
        (5.72, 7.78, "تحت الخمسطعش؟ ما في حساب."), (7.8, 9.45, "من خمسطعش لسبعطعش؟"), (9.5, 12.58, "حسابك خاص غصب عنك، وما في بث مباشر."),
        (12.6, 15.28, "وإنت يا كبير؟ لا تفكّر حالك برّا القصة."), (15.32, 18.98, "الحسابات القديمة لازم تتأكّد قبل ٣١ آذار."),
        (19.16, 21.06, "كيف؟ عن طريق e-Devlet."), (21.12, 23.3, "والمنصّة ما بتاخد اسمك ولا رقمك،"), (23.36, 25.45, "بس بتعرف إذا عمرك فوق الحد."),
        (25.57, 27.45, "طيّب والأجانب المقيمين؟"), (27.48, 29.0, "هون لسّا الصورة مو واضحة،"), (29.0, 31.55, "فلا تصدّق أي شرح قبل الإعلان الرسمي."),
        (31.66, 35.2, "هلّق قلّي: إنت مع منع الصغار… ولا ضدّه؟")]

def stamp(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
(W / "yas.srt").write_text("".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n" for i, (a, b, s) in enumerate(SUBS, 1)), encoding="utf-8")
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
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / ("stills" if stills else "frames")), str(ROOT / "src/yas/scene.html"),
                str(int(TOTAL * 30))] + ([stills] if stills else []), check=True)
if stills:
    sys.exit()
events = [(t, "pop") for t in (2.2, 3.1, 5.9, 8.4, 10.1, 11.35, 13.75, 16.5, 17.6, 20.2, 21.15, 22.16, 22.76, 24.1, 27.45, 32.7, 34.1, 34.9)]
events += [(t, "impact") for t in (0.1, 7.05, 29.25)] + [(t, "whoosh") for t in (4.3, 6.6, 7.8, 12.6, 15.3, 19.1, 25.5, 31.6)]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.mp3"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];" + audio.mix_filter([1], 2, 3, 3.0, TOTAL),
     "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", str(W / "yas.mp4")])
print("جاهز")
