"""إعلان KORAY Ehliyet 9:16: python3 src/koray/build.py [ثوانٍ,للمعاينة]
المدخلات في output/koray: voice.mp3 و rec/ (إطارات تسجيل الشاشة 30fps بعرض 720) و icon.png"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src/episode"))
import audio
W = ROOT / "output/koray"
TOTAL = 39.8
# (بداية المقطع، الكلمات، توقيت كل كلمة)
GROUPS = [
 ("Ehliyet teorik sınavına mı hazırlanıyorsun?", [0,.48,.8,1.16,1.28]),
 ("Binlerce sorunun içinde", [2.48,3,3.4]),
 ("kaybolmana gerek yok!", [3.76,4.36,4.68]),
 ("KORAY Ehliyet'te", [5.32,5.68]),
 ("224 seçilmiş soru,", [6.48,7.28,7.84]),
 ("4 seviyeye ayrıldı.", [8.36,8.56,9.12]),
 ("Bunların 65'i resimli:", [9.97,10.4,11.08]),
 ("ikaz lambaları, trafik işaretleri", [11.96,12.28,12.96,13.36]),
 ("ve sürüş durumları.", [14.08,14.32,14.64]),
 ("Yöntem çok basit:", [15.52,15.96,16.16]),
 ("seviyeyi aç, cevabını seç,", [16.88,17.36,18,18.6]),
 ("doğrusunu anında gör.", [19.12,19.68,20.2]),
 ("Sonra yanlışlarını tekrar et,", [20.92,21.2,21.76,22.24]),
 ("aklında kalsın.", [22.6,22.96]),
 ("Giriş çok kolay:", [23.76,24,24.24]),
 ("sadece telefon numaran.", [24.76,25.2,25.6]),
 ("E-posta yok, şifre yok.", [26.2,26.72,27.2,27.56]),
 ("İlk 15 soru da ücretsiz.", [28.12,28.4,28.72,29,29.12]),
 ("KORAY Ehliyet'i hemen dene.", [30.08,30.4,30.96,31.32]),
 ("İlk 15 soruyu ücretsiz çöz,", [32,32.24,32.56,32.96,33.52]),
 ("aktivasyon için bize yaz", [34.16,34.64,34.88,35.16]),
 ("ve bugün hazırlanmaya başla!", [35.52,35.76,36.12,36.8]),
]
words = []
for g, (s, times) in enumerate(GROUPS):
    ws = s.split()
    assert len(ws) == len(times), s
    for k, (w, t) in enumerate(zip(ws, times)):
        words.append([w, t, times[k + 1] if k + 1 < len(ws) else t + .6, g])
(W / "spec.json").write_text(json.dumps({"words": words}), encoding="utf-8")
js = """
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const d=JSON.parse(fs.readFileSync(process.argv[1])),out=process.argv[2];fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files']});const n=+process.argv[4];let next=0;const only=process.argv[5]?process.argv[5].split(',').map(x=>Math.round(x*30)):null;
async function work(){const p=await b.newPage({viewport:{width:1080,height:1920}});const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('file://'+process.argv[3]);await p.evaluate(d=>init(d),d);
for(let i=next++;i<(only?only.length:n);i=next++){await p.evaluate(t=>render(t),(only?only[i]:i)/30);await p.screenshot({path:path.join(out,String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:93});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
"""
stills = sys.argv[1] if len(sys.argv) > 1 else None
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / ("stills" if stills else "frames")), str(ROOT / "src/koray/scene.html"),
                str(int(TOTAL * 30))] + ([stills] if stills else []), check=True)
if stills:
    sys.exit()
events = [(t, "whoosh") for t in (5.3, 15.45, 23.72, 30.05)] + [(t, "pop") for t in (9.95, 16.4, 19.0, 21.4, 28.6, 30.6, 31.95)]
audio.sfx_track(events, TOTAL, W / "sfx.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", str(W / "frames/%05d.jpg"), "-i", str(W / "voice.mp3"), "-i", str(W / "sfx.wav"),
    "-filter_complex", "[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v];"
    f"[1:a]aresample=48000,apad,atrim=0:{TOTAL}[a1];[2:a]aresample=48000,volume=0.4[a2];[a1][a2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo[a]",
    "-map", "[v]", "-map", "[a]", "-t", str(TOTAL), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(W / "koray.mp4")], check=True)
print("جاهز")
