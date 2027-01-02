"""توقيت الكلمات بتفريغ محلي مجاني (faster-whisper)."""
import json, subprocess
import numpy as np
from faster_whisper import WhisperModel
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "output/region/voice_full.mp3", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(np.frombuffer(raw, np.float32).copy(), language="ar", word_timestamps=True)
w = [[round(x.start, 2), round(x.end, 2), x.word.strip()] for s in segs for x in s.words]
json.dump(w, open("output/region/words.json", "w"), ensure_ascii=False)
print(len(w)); print(" ".join(f"{a}:{t}" for a, b, t in w))
