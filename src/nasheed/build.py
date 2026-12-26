"""إخراج إنشادي من تسجيل صوتي، دون آلات: صدى قاعة ناعم + كورال من الصوت نفسه على نغمة القرار.
  python3 src/nasheed/build.py تسجيل.m4a ناتج.mp3 --keep 4.6-40.68 --keep 42.15-103.45"""
import argparse, subprocess, tempfile, wave
from pathlib import Path
import numpy as np

SR = 48000


def ff(*a):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, a)], check=True)


def load(path, af="anull"):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-af", af, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def save(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1 if x.ndim == 1 else x.shape[1]), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def pitch_track(x, hop=2400, size=4096):
    out = []
    for i in range(0, len(x) - size, hop):
        s = x[i:i + size] - x[i:i + size].mean()
        if np.sqrt(np.mean(s * s)) < 0.03:
            out.append(0.0)
            continue
        f = np.fft.rfft(s, 2 * size)
        ac = np.fft.irfft(f * np.conj(f))[:size]
        lo, hi = SR // 600, SR // 80
        peak = ac[lo:hi].max()
        k = lo + int(np.argmax(ac[lo:hi] > 0.9 * peak))  # أول قمة قوية تتفادى خطأ الأوكتاف
        while k + 1 < hi and ac[k + 1] > ac[k]:
            k += 1
        out.append(SR / k if peak > 0.4 * ac[0] else 0.0)
    return np.array(out), hop


def main():
    p = argparse.ArgumentParser()
    p.add_argument("src"), p.add_argument("out"), p.add_argument("--keep", action="append", required=True)
    a = p.parse_args()
    clean = load(a.src, "adeclip,highpass=f=80,afftdn=nf=-40")
    parts = [clean[int(float(s) * SR):int(float(e) * SR)].copy() for s, e in (k.split("-") for k in a.keep)]
    n = int(0.08 * SR)
    voice = parts[0]
    for q in parts[1:]:
        r = np.linspace(0, 1, n)
        voice = np.concatenate([voice[:-n], voice[-n:] * (1 - r) + q[:n] * r, q[n:]])
    voice = np.concatenate([voice, np.zeros(int(2.0 * SR))])

    # نغمة القرار: أكثر نغمة مستقرة تنتهي عليها الجمل
    f0, hop = pitch_track(voice)
    midi = np.where(f0 > 0, 69 + 12 * np.log2(np.maximum(f0, 1) / 440), np.nan)
    runs, i = [], 0
    while i < len(midi):
        j = i + 1
        while j < len(midi) and not np.isnan(midi[i]) and not np.isnan(midi[j]) and abs(midi[j] - midi[i]) < 0.5:
            j += 1
        if not np.isnan(midi[i]) and j - i >= 8:
            end = j >= len(midi) - 1 or np.isnan(midi[j:j + 6]).mean() > 0.5
            runs.append((i, j, float(np.median(midi[i:j])), end))
        i = j
    hist = np.zeros(12)
    for i, j, m, end in runs:
        hist[int(round(m)) % 12] += (j - i) * (3 if end else 1)
    tonic = int(np.argmax(hist))
    # عيّنة «مدّ» من صوتك على القرار (أو أقرب نغمة) لبناء الكورال
    best = max(runs, key=lambda r: (int(round(r[2])) % 12 == tonic, r[1] - r[0]))
    seg = voice[best[0] * hop + hop: best[1] * hop].copy()
    src_midi = best[2]
    target = 48 + tonic  # القرار في الأوكتاف المنخفض المريح
    if target - src_midi < -12:
        target += 12
    print(f"القرار {tonic} · عيّنة المدّ {len(seg) / SR:.1f}ث عند {src_midi:.1f}")

    total = len(voice)
    grain = min(int(0.35 * SR), len(seg) // 2 * 2)
    win = np.hanning(grain)
    rng = np.random.default_rng(3)

    def sustain():
        out, weight = np.zeros(total + grain), np.zeros(total + grain)
        for pos in range(0, total, grain // 4):
            s = rng.integers(0, len(seg) - grain + 1)
            out[pos:pos + grain] += seg[s:s + grain] * win
            weight[pos:pos + grain] += win
        return (out / np.maximum(weight, 1e-6))[:total]

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        pad = np.zeros((total, 2))
        # القرار وخامسته، بأصوات متعددة موزعة يميناً ويساراً
        for k, (semi, gain, pan, det) in enumerate([(0, 1.0, .25, -.07), (0, 1.0, .75, .07), (7, .45, .15, .05), (7, .45, .85, -.05), (12, .3, .5, .03)]):
            save(tmp / "g.wav", sustain())
            ff("-i", tmp / "g.wav", "-af", f"rubberband=pitch={2 ** ((target + semi + det - src_midi) / 12):.5f}:formant=preserved,lowpass=f=1800,highpass=f=110", tmp / f"p{k}.wav")
            y = load(tmp / f"p{k}.wav")[:total]
            y = np.pad(y, (0, total - len(y)))
            pad[:, 0] += y * gain * (1 - pan)
            pad[:, 1] += y * gain * pan
        # الكورال يتنفس مع الإنشاد: يعلو معه ويبقى خافتاً في السكتات
        env = np.sqrt(np.convolve(voice ** 2, np.ones(SR) / SR, mode="same").clip(0))
        env = np.clip(env / np.percentile(env, 80), 0.35, 1.0)
        fade = np.minimum(1, np.arange(total) / (2 * SR)) * np.minimum(1, np.arange(total)[::-1] / (1.8 * SR))
        lead_rms = np.sqrt(np.mean(voice[np.abs(voice) > 0.02] ** 2))
        pad *= (lead_rms * 0.20 / np.sqrt(np.mean(pad ** 2))) * (env * fade)[:, None]
        # صدى قاعة ناعم (استجابة نبضية مولَّدة) بدل التكرار
        t = np.arange(int(2.4 * SR)) / SR
        ir = rng.standard_normal((len(t), 2)) * np.exp(-t * 3.2)[:, None]
        ir[:int(0.035 * SR)] = 0
        k = np.ones(9) / 9
        ir = np.stack([np.convolve(ir[:, c], k, mode="same") for c in (0, 1)], axis=1)
        ir /= np.sqrt((ir ** 2).sum(axis=0))
        size = 1 << int(np.ceil(np.log2(total + len(ir))))

        def hall(x, c):
            return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir[:, c], size), size)[:total]

        save(tmp / "lead.wav", voice * 0.9)
        ff("-i", tmp / "lead.wav", "-af", "equalizer=f=200:t=q:w=1:g=1.5,equalizer=f=400:t=q:w=1.2:g=-2,"
           "equalizer=f=3000:t=q:w=1:g=2,treble=g=2:f=9000,deesser=i=0.3,acompressor=threshold=-18dB:ratio=3:attack=8:release=180:makeup=2",
           tmp / "proc.wav")
        lead = load(tmp / "proc.wav")[:total]
        lead = np.pad(lead, (0, total - len(lead)))
        mix = np.stack([lead + 0.16 * hall(lead, c) + 0.8 * pad[:, c] + 0.35 * hall(pad[:, c], c) for c in (0, 1)], axis=1)
        mix /= max(1.0, np.abs(mix).max() / 0.95)
        save(tmp / "mix.wav", mix)
        ff("-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-b:a", "192k", a.out)


if __name__ == "__main__":
    main()
