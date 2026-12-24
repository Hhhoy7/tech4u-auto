"""مؤثرات صوتية مولّدة برمجياً (مجانية وبلا حقوق) ومزج الصوت النهائي."""
import math, random, struct, subprocess, wave

SR = 48000


def _whoosh(n, rng):
    out, low = [], 0.0
    for i in range(n):
        p = i / n
        k = 0.02 + 0.25 * math.sin(math.pi * p) ** 2   # مرشّح ينفتح ثم ينغلق
        low += k * (rng.uniform(-1, 1) - low)
        out.append(low * math.sin(math.pi * p) ** 2 * 0.9)
    return out


def _pop(n, rng):
    return [math.sin(2 * math.pi * (520 + 380 * math.exp(-i / 700)) * i / SR) * math.exp(-i / 1100) * 0.35
            * min(1, i / 60) for i in range(n)]


def _impact(n, rng):
    return [math.sin(2 * math.pi * (48 + 60 * math.exp(-i / 2500)) * i / SR) * math.exp(-i / 6000) * 0.8
            * min(1, i / 90) for i in range(n)]


KINDS = {"whoosh": (_whoosh, 0.38, -0.19), "pop": (_pop, 0.12, 0.0), "impact": (_impact, 0.5, 0.0)}


def sfx_track(events, total, path):
    """events: [(ثانية, نوع)] → ملف WAV أحادي بطول الفيديو."""
    rng = random.Random(7)
    buf = [0.0] * int(total * SR + SR)
    cache = {}
    for t, kind in events:
        fn, length, lead = KINDS[kind]
        if kind not in cache:
            cache[kind] = fn(int(length * SR), rng)
        start = max(0, int((t + lead) * SR))
        for i, v in enumerate(cache[kind][:len(buf) - start]):
            buf[start + i] += v
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        data = buf[:int(total * SR)]
        w.writeframes(struct.pack(f"<{len(data)}h", *(int(max(-1, min(1, v)) * 32000) for v in data)))


def ambience(total, path):
    """صوت خلفية غير موسيقي (همس غرفة) مولّد برمجياً: ضجيج بني مرشَّح، مجاني وبلا حقوق."""
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                    f"anoisesrc=color=brown:amplitude=0.12:sample_rate={SR}:seed=7:d={total:.3f}",
                    "-af", "highpass=f=90,lowpass=f=900", str(path)], check=True)


def mix_filter(voices, sfx, music, gap, total):
    """voices: أرقام مدخلات الأقسام، sfx/music: رقم المدخل أو None. يعيد سلسلة filter_complex تنتهي بـ [a]."""
    fmt = "aresample=48000,aformat=channel_layouts=stereo"
    parts, mix = [], []
    if voices:
        parts += [f"[{i}:a]{fmt},apad=pad_dur={gap}[v{i}]" for i in voices]
        chain = "".join(f"[v{i}]" for i in voices)
        parts.append(f"{chain}concat=n={len(voices)}:v=0:a=1,apad,atrim=0:{total:.3f}[voice]")
        if music is not None:
            parts.append("[voice]asplit=2[voice][key]")
        mix.append("[voice]")
    if sfx is not None:
        parts.append(f"[{sfx}:a]{fmt},volume=0.55[sfx]")
        mix.append("[sfx]")
    if music is not None:
        fade = max(0.0, total - 2.5)
        parts.append(f"[{music}:a]{fmt},atrim=0:{total:.3f},volume=0.22,afade=t=in:d=1,afade=t=out:st={fade:.2f}:d=2.5[bed]")
        if voices:  # الخلفية تنخفض تلقائياً أثناء الكلام
            parts.append("[bed][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350[bed]")
        mix.append("[bed]")
    if not mix:
        return None
    parts.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,"
                 f"atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    return ";".join(parts)
