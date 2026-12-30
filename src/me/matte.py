"""يقصّ الخلفية من مقطع التصوير: python3 src/me/matte.py (output/me/clip.mp4 ← output/me/cut/*.webp)"""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session

W = Path(__file__).resolve().parents[2] / "output/me"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(W / "clip.mp4"), "-vf", "fps=30,scale=1080:1920:flags=lanczos",
                "-q:v", "2", str(W / "raw/%05d.jpg")], check=True)
files = sorted((W / "raw").glob("*.jpg"))
session = new_session("u2net_human_seg")
def mask(p):
    m = session.predict(Image.open(p).convert("RGB"))[0]
    return np.asarray(m.convert("L"), dtype=np.float32) / 255
prev = cur = mask(files[0])
for i, p in enumerate(files):
    nxt = mask(files[i + 1]) if i + 1 < len(files) else cur
    a = np.clip(((prev + 2 * cur + nxt) / 4 - .5) * 1.8 + .5, 0, 1)
    alpha = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    rgba = Image.open(p).convert("RGB"); rgba.putalpha(alpha)
    rgba.save(W / "cut" / (p.stem + ".webp"), quality=90, method=2)
    prev, cur = cur, nxt
print("تم", len(files))
