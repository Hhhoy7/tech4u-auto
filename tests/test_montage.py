"""اختبار خط المونتاج كاملاً بملفات مولّدة محلياً (دون أي رصيد): python tests/test_montage.py"""
import json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "src" / "episode"))
from align import fit
from parse import parse


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


# مطابقة الكلمات: كلمة لم تُسمع تأخذ مكانها بين جارتيها
times, matched = fit(["هذا", "اختبار", "قصير"], [("هذا", 0.0, 0.4), ("قصير", 1.0, 1.5)], 2.0)
assert times == [(0.0, 0.4), (0.4, 1.0), (1.0, 1.5)] and round(matched, 2) == 0.67, times

voice = ROOT / "output" / "mini" / "voice"
voice.mkdir(parents=True, exist_ok=True)
assets = FIX / "assets"
(assets / "mini").mkdir(parents=True, exist_ok=True)
(assets / "ambience").mkdir(parents=True, exist_ok=True)
scenes = parse(FIX / "mini.md")
assert [s["kind"] for s in scenes] == ["GFX", "STK", "STK", "GFX"] and scenes[0]["text"].startswith("هذا")
for sec in (1, 2):
    text = " ".join(s["text"] for s in scenes if s["sec"] == sec)
    mp3 = voice / f"section-{sec:02d}.mp3"
    words = text.split()
    ff("-f", "lavfi", "-i", f"sine=f=180:d={0.4 * len(words):.2f}", "-ar", "48000", str(mp3))
    mp3.with_suffix(".words.json").write_text(json.dumps(
        [{"text": w, "start": 0.4 * i, "end": 0.4 * i + 0.3} for i, w in enumerate(words)], ensure_ascii=False),
        encoding="utf-8")
ff("-f", "lavfi", "-i", "testsrc2=s=1280x720", "-frames:v", "1", str(assets / "mini" / "002.jpg"))
ff("-f", "lavfi", "-i", "testsrc=s=1280x720:r=24:d=2", "-pix_fmt", "yuv420p", str(assets / "mini" / "003.mp4"))
ff("-f", "lavfi", "-i", "sine=f=220:d=6", "-af", "volume=0.6", str(assets / "ambience" / "bed.mp3"))

subprocess.run([sys.executable, str(ROOT / "src" / "episode" / "build.py"), str(FIX / "mini.md")], check=True)
expected = sum(0.4 * len(s["text"].split()) for s in scenes)
got = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            str(ROOT / "output" / "mini" / "mini.mp4")], capture_output=True, text=True).stdout)
assert abs(got - expected) < 1.5, (got, expected)
subprocess.run([sys.executable, str(ROOT / "src" / "episode" / "shorts.py"), str(FIX / "mini.md"),
                "--min", "1"], check=True)
shorts = sorted((ROOT / "output" / "mini" / "shorts").glob("*.mp4"))
size = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                       "-of", "csv=p=0", str(shorts[0])], capture_output=True, text=True).stdout.strip()
assert len(shorts) == 2 and size == "1080,1920", (shorts, size)
shutil.rmtree(assets)
print("نجح الاختبار")
