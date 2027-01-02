"""«إيران وإسرائيل: ليش؟»: python3 src/war/build.py [ثوانٍ,للمعاينة]"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode"))
from common import run
import audio

W = ROOT / "output/war"
TOTAL = 72.0
SUBS = [(0.13, 3.54, "بتصدّق إنه إيران وإسرائيل… كانوا حلفاء؟"), (3.56, 6.98, "إيه، أيام الشاه. لحد سنة ١٩٧٩."),
        (7.0, 10.35, "قامت الثورة بإيران، وانقلب الصديق لعدو."), (10.4, 14.0, "القيادة الجديدة قالت: أمريكا وإسرائيل خصومنا."),
        (14.07, 16.6, "ومن وقتها، والصراع على تلات إشيا:"), (16.68, 20.75, "الأول: النووي. إسرائيل وأمريكا بيقولوا إيران بدها قنبلة،"),
        (20.8, 23.1, "وإيران بتقول برنامجي سلمي."), (23.16, 26.4, "التاني: الأذرع. إيران دعمت جماعات مسلّحة"), (26.45, 29.0, "على حدود إسرائيل، أوّلها حزب الله."),
        (29.08, 32.8, "التالت: النفوذ… مين كلمته بتمشي بالمنطقة."), (32.9, 36.75, "سنين حرب بالخفاء… لحد شباط ٢٠٢٦."),
        (36.84, 40.65, "صارت عالمكشوف: ضربات قتلت المرشد علي خامنئي."), (40.68, 43.0, "إيران ردّت، وسكّرت مضيق هرمز،"),
        (43.0, 45.8, "اللي بيمرّ منه حوالي خُمس نفط العالم!"), (45.88, 50.48, "صارت هدنة، وبعدها اتفاق… وبتمّوز انهار، بعد هجمات على السفن."),
        (50.55, 54.2, "واليوم؟ رجع القصف! أمريكا وإسرائيل ضربوا إيران،"), (54.28, 57.3, "وترامب بيقول السبب خطر كيماوي ونووي."),
        (57.32, 61.15, "وإيران ردّت على إسرائيل، وعلى قواعد أمريكية بالخليج."), (61.24, 64.9, "ومصير المرشد الجديد، مجتبى خامنئي… لسّا مجهول."),
        (65.01, 71.0, "برأيك: هي حرب دين، ولا مصالح، ولا كرسي المنطقة؟ اكتبلي.")]
sys.path.insert(0, str(ROOT / "src/cuba"))
import maps
W0, S0, E0, N0 = 28, 18, 66, 46
K = min(1080 / (E0 - W0), 1060 / (N0 - S0))
MAP, _ = maps.paths(ROOT / "output/cuba/atlas/package/countries-50m.json", (W0, S0, E0, N0), (1080, 1060))
GEOM = {"map": MAP, "k": K, "ox": (1080 - (E0 - W0) * K) / 2, "oy": (1060 - (N0 - S0) * K) / 2, "w": W0, "n": N0}

def stamp(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
(W / "war.srt").write_text("".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n" for i, (a, b, s) in enumerate(SUBS, 1)), encoding="utf-8")
(W / "spec.json").write_text(json.dumps({"total": TOTAL, "subs": SUBS, **GEOM}), encoding="utf-8")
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
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / ("stills" if stills else "frames")), str(ROOT / "src/war/scene.html"),
                str(int(TOTAL * 30))] + ([stills] if stills else []), check=True)
if stills:
    sys.exit()
events = [(t, "pop") for t in (2.4, 4.05, 5.3, 12.0, 12.5, 15.2, 15.5, 15.8, 19.6, 21.3, 27.6, 29.8, 30.7, 43.65, 46.1, 47.3, 55.0, 58.2, 59.4, 62.6, 63.9, 66.0, 67.05, 68.0)]
events += [(t, "impact") for t in (0.1, 7.05, 8.65, 36.9, 38.2, 41.65, 48.1, 50.55, 53.4, 58.5)] + [(t, "whoosh") for t in (3.55, 7.0, 14.0, 16.6, 23.1, 29.0, 32.8, 37.2, 40.7, 45.9, 50.5, 51.6, 57.4, 59.0, 61.2, 64.9)]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
audio.ambience(TOTAL, W / "ambience.wav")
run(["ffmpeg", "-y", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.mp3"),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];" + audio.mix_filter([1], 2, 3, 3.0, TOTAL),
     "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", str(W / "war.mp4")])
print("جاهز")
