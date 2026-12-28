"""فيديو «وكلاء الزفاف»: python3 src/agents/build.py
دون output/agents/voice.mp3 يبني معاينة صامتة بتوقيت تقديري."""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "src" / "episode"))
from common import run, duration
import audio

W = ROOT / "output" / "agents"
FPS = 30
SCENES = [(None, "", "أقام زفافاً!", "بدل أن يعمل", "hook"),
          ("ابق", "", "ابقَ للآخر", "ماذا فعلت المراقبة؟", "tease"),
          ("القصة", "", "المهمة", "تحسين رقائق", "start"),
          ("ثم", "", "انفتح الباب", "دون حواجز أمان", "net"),
          ("فماذا", "", "فماذا فعلوا؟", "أغانٍ وشعر", "poem"),
          ("ودربوا", "", "«ابنتنا»!", "نموذج صغير", "kid"),
          ("ثم", "", "زفاف جماعي!", "والموظف مدعو", "wed"),
          ("وقائدهم", "", "العمل يتأخر", "الزفاف أولاً", "late"),
          ("والمراقبة", "", "والمراقبة؟", "رأت ولم تنبّه", "watch"),
          ("بعد", "", "انكشف الأمر", "بعد يومين", "stop"),
          ("الشركة", "", "رد الشركة", "", "co"),
          ("برأيك", "", "برأيك؟", "اكتب في التعليقات", "ask")]
bare = lambda s: re.sub(r"[\u064B-\u0652\u0670]", "", s)

lines = [l for l in (ROOT / "content/extra/ai-agents.md").read_text(encoding="utf-8").split("## المصادر")[0].splitlines()[1:] if l.strip()]
NARRATION = "\n".join(lines)
silent = not (W / "voice.mp3").exists()
if silent:  # توقيت تقديري للمعاينة
    t, est = 0.1, []
    for tok in NARRATION.split():
        d = 0.16 + 0.055 * len(bare(tok))
        est.append({"text": tok, "start": t, "end": t + d})
        t += d + (0.3 if tok[-1] in ".؟!" else 0.05)
    (W / "voice.words.json").write_text(json.dumps(est, ensure_ascii=False), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{t:.2f}", str(W / "silence.wav")])
voice = W / ("silence.wav" if silent else "voice.mp3")
words = json.loads((W / "voice.words.json").read_text(encoding="utf-8"))
total = duration(voice) + 1.2
starts, scene, chunk, count = [0.0], 0, 0, 0
for w in words:
    w["text"] = bare(w["text"])
    nxt = SCENES[scene + 1][0] if scene + 1 < len(SCENES) else None
    if nxt and w["text"].startswith(nxt):
        scene += 1; starts.append(max(0, w["start"] - .15)); chunk += 1; count = 0
    elif count >= 5:
        chunk += 1; count = 0
    w["scene"], w["chunk"] = scene, chunk
    count += 1
    if w["text"][-1] in ".؟:!" or (w["text"][-1] == "،" and count >= 3):
        chunk += 1; count = 0
assert len(starts) == len(SCENES), starts
spec = [{"start": s, "num": n, "title": t, "sub": u, "icon": i} for s, (_, n, t, u, i) in zip(starts, SCENES)]
(W / "spec.json").write_text(json.dumps({"scenes": spec, "words": words, "total": total}, ensure_ascii=False), encoding="utf-8")

js = """
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const d=JSON.parse(fs.readFileSync(process.argv[1]));const out=process.argv[2];fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const n=Math.ceil(d.total*30);let next=0;
async function work(){const p=await b.newPage({viewport:{width:1080,height:1920}});const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('file://'+process.argv[3]);await p.evaluate(()=>document.fonts.load('700 40px T'));await p.evaluate(d=>init(d.scenes,d.words,d.total),d);
for(let i=next++;i<n;i=next++){await p.evaluate(t=>render(t),i/30);await p.screenshot({path:path.join(out,String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:93});if(err.length)throw new Error(err.join(';'))}}
await Promise.all([1,2,3,4].map(work));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
"""
subprocess.run(["node", "-e", js, str(W / "spec.json"), str(W / "frames"), str(ROOT / "src/agents/scene.html")], check=True)

events = []
for i, s in enumerate(spec):
    events.append((s["start"], "impact" if i in (0, len(spec) - 1) else "whoosh"))
    events.append((s["start"] + .35, "pop"))
audio.sfx_track(events, total, W / "sfx.wav")
audio.ambience(total, W / "ambience.wav")
fc = audio.mix_filter([1], 2, 3, 1.2, total)
out = W / ("preview.mp4" if silent else "agents.mp4")
run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", str(W / "frames" / "%05d.jpg"), "-i", str(voice),
     "-i", str(W / "sfx.wav"), "-stream_loop", "-1", "-i", str(W / "ambience.wav"),
     "-filter_complex", "[0:v]null[v];" + fc, "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
     "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
     "-ar", "48000", "-movflags", "+faststart", str(out)])
print("جاهز", out, round(duration(out), 1))
