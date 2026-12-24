"""فحص الفيديو قبل تسليمه: python src/episode/qa.py video.mp4 [المدة المتوقعة]"""
import json, re, subprocess, sys


def _ff(path, *args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), *args, "-f", "null", "-"],
                          capture_output=True, text=True).stderr


def _blank(path, step=2):
    """ثوانٍ يكون فيها كل ما فوق منطقة الترجمة لوناً واحداً؛ لقطتان متتاليتان = مشهد فارغ."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf",
                          f"fps=1/{step},crop=iw:ih*0.8:0:0,scale=160:72,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    n = 160 * 72
    flat = [max(f) - min(f) < 24 for f in (raw[i:i + n] for i in range(0, len(raw), n))]
    return [i * step for i in range(1, len(flat)) if flat[i] and flat[i - 1] and not (i > 1 and flat[i - 2])]


def check(path, expected=None):
    """يعيد (أخطاء، تنبيهات، أرقام)."""
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                                      str(path)], capture_output=True, text=True, check=True).stdout)
    streams = {s["codec_type"]: s for s in info["streams"]}
    v, dur = streams["video"], float(info["format"]["duration"])
    errors, warns = [], []
    stats = {"duration": round(dur, 2), "size": f"{v['width']}x{v['height']}", "fps": v["r_frame_rate"]}
    if (v["width"], v["height"]) != (1920, 1080):
        errors.append(f"المقاس {stats['size']} بدل 1920x1080")
    if expected and abs(dur - expected) > 0.5:
        errors.append(f"المدة {dur:.1f} ث والمتوقعة {expected:.1f} ث")
    log = _ff(path, "-vf", "blackdetect=d=0.25:pix_th=0.05,freezedetect=n=-55dB:d=4", "-an")
    for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log):
        errors.append(f"شاشة سوداء من {float(a):.1f} إلى {float(b):.1f} ث")
    for a in re.findall(r"freeze_start: ([\d.]+)", log):
        warns.append(f"صورة شبه ثابتة أكثر من 4 ث عند {float(a):.1f} ث")
    for t in _blank(path):
        errors.append(f"مشهد فارغ (عنوان ومحتوى غير ظاهرين) عند {t:.0f} ث")
    if "audio" in streams:
        log = _ff(path, "-vn", "-af", "ebur128=peak=true")
        summary = log[log.rfind("Summary:"):]
        lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
        peak = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary).group(1))
        stats.update(lufs=lufs, peak=peak)
        if not -16.5 <= lufs <= -12:
            warns.append(f"مستوى الصوت {lufs} LUFS (المطلوب قرابة -14)")
        if peak > -0.5:
            errors.append(f"ذروة الصوت {peak} dB (تشويه محتمل)")
    else:
        warns.append("لا يوجد مسار صوت")
    return errors, warns, stats


def report(errors, warns, stats):
    lines = [f"{k}: {v}" for k, v in stats.items()]
    lines += [f"خطأ: {e}" for e in errors] + [f"تنبيه: {w}" for w in warns]
    lines.append("النتيجة: ناجح" if not errors else "النتيجة: يحتاج إصلاح")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    res = check(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else None)
    print(report(*res), end="")
    sys.exit(1 if res[0] else 0)
