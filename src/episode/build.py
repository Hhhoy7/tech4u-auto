"""إنتاج حلقة يدوية: python src/episode/build.py content/episodes/01-ai-tools.md [--preview]

الصوت: ملف لكل قسم في output/<الحلقة>/voice/section-01.mp3 ... (--narration يكتب نص كل قسم).
--preview يبني فيديو بمدد تقديرية دون تعليق صوتي.

اختياري بجانب ملف الحلقة:
  assets/<الحلقة>/007.mp4|jpg|png   لقطة Flow أو صورة مولّدة تحل محل رسم المشهد 7
  assets/ambience/*.mp3             أصوات خلفية غير موسيقية (أول ملف)، وإلا يُولَّد همس غرفة خافت. القناة بلا موسيقى.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ROOT, run, duration
import subtitles, visuals
import audio, qa
from align import align, norm
from parse import parse

W, H, FPS, GAP = 1920, 1080, 30, 0.35
IMAGES, VIDEOS = (".jpg", ".jpeg", ".png", ".webp"), (".mp4", ".mov", ".webm")


def silences(path):
    r = subprocess.run(["ffmpeg", "-i", str(path), "-af", "silencedetect=noise=-35dB:d=0.18", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return [(a + b) / 2 for a, b in zip(starts, ends)]


def split(rows, total, pauses):
    """يقسم مدة القسم على جمله حسب عدد الحروف، ويشدّ كل حد إلى أقرب وقفة."""
    chars = [len(r["text"]) for r in rows]
    cuts, acc = [0.0], 0
    for c in chars[:-1]:
        acc += c
        guess = total * acc / sum(chars)
        near = [p for p in pauses if abs(p - guess) < 1.2 and p > cuts[-1] + 1]
        cuts.append(min(near, key=lambda p: abs(p - guess)) if near else guess)
    cuts.append(total)
    return [b - a for a, b in zip(cuts, cuts[1:])]


def estimate(words, t0, t1):
    chars = [len(w) + 1 for w in words]
    t, out = t0, []
    for c in chars:
        d = (t1 - t0) * c / sum(chars)
        out.append((t, t + d))
        t += d
    return out


def timeline(scenes, voice_dir, preview):
    """يحدد مدة كل مشهد وتوقيت كلماته (r["words"] نسبةً إلى بداية المشهد)."""
    audios = []
    for sec in sorted({s["sec"] for s in scenes}):
        rows = [s for s in scenes if s["sec"] == sec]
        times = None
        if preview:
            durs = [max(2.8, len(r["text"].split()) * 60 / 140) for r in rows]
        else:
            f = voice_dir / f"section-{sec:02d}.mp3"
            if not f.exists():
                raise SystemExit(f"الصوت ناقص: {f}")
            total = duration(f)
            audios.append(f)
            times = align(f, [w for r in rows for w in r["text"].split()], total)
            if times:  # حد المشهد قبيل أول كلمة فيه
                firsts, i = [], 0
                for r in rows:
                    firsts.append(times[i][0])
                    i += len(r["text"].split())
                cuts = [0.0]
                for t in firsts[1:]:
                    cuts.append(max(cuts[-1] + 0.5, t - 0.12))
                cuts.append(max(total, cuts[-1] + 0.5))
                durs = [b - a for a, b in zip(cuts, cuts[1:])]
            else:
                durs = split(rows, total, silences(f))
            durs[-1] += GAP
        base, i = 0.0, 0
        for r, d in zip(rows, durs):
            words = r["text"].split()
            if times:
                r["words"] = [(max(0.0, a - base), max(0.0, b - base)) for a, b in times[i:i + len(words)]]
            else:
                r["words"] = estimate(words, 0.0, max(0.5, d - 0.2))
            r["dur"] = d
            base += d
            i += len(words)
    t = 0.0
    for s in scenes:
        s["start"] = t
        t += s["dur"]
        s["frames"] = round(t * FPS) - round(s["start"] * FPS)
    return audios


def cues(scene, visual):
    """متى يظهر كل عنصر على الشاشة: لحظة نطقه إن ذُكر، وإلا موزعاً على أول المشهد."""
    items = (visual or {}).get("items") or (visual or {}).get("files") or (visual or {}).get("chips") or []
    spoken = [norm(w) for w in scene["text"].split()]
    out, last = [], 0.0
    for i, item in enumerate(items):
        label = item[0] if isinstance(item, list) else item
        keys = [norm(w) for w in str(label).split() if len(norm(w)) > 2]
        hit = next((scene["words"][j][0] for j, w in enumerate(spoken)
                    if keys and keys[0] in w and scene["words"][j][0] >= last), None)
        t = hit if hit is not None else last + min(0.45, scene["dur"] * 0.6 / len(items))
        t = min(max(t - 0.05, 0.15), max(0.15, scene["dur"] - 0.6))
        out.append(round(t, 2))
        last = t
    return out


def find_asset(folder, n):
    for ext in VIDEOS + IMAGES:
        f = folder / f"{n:03d}{ext}"
        if f.exists():
            return f
    return None


def scene_video(s, frames_dir, clip, out):
    enc = ["-frames:v", str(s["frames"]), "-r", str(FPS), "-c:v", "libx264", "-preset", "medium",
           "-crf", "19", "-pix_fmt", "yuv420p", "-an", str(out)]
    seq = frames_dir / f"{s['n']:03d}"
    if clip is None:
        run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", str(seq / "%04d.jpg"),
             "-vf", f"tpad=stop_mode=clone:stop=-1,scale={W}:{H}", *enc])
        return
    if clip.suffix.lower() in IMAGES:  # تقريب بطيء على الصورة
        src = ["-i", str(clip)]
        bg = (f"[0:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
              f"zoompan=z='1+0.10*on/{s['frames']}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':"
              f"d={s['frames']}:s={W}x{H}:fps={FPS}")
    else:
        src = ["-stream_loop", "-1", "-i", str(clip)]
        bg = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
    fc = f"{bg},eq=brightness=-0.06[b];[b][1:v]overlay=0:0:eof_action=repeat[v]"
    run(["ffmpeg", "-y", *src, "-framerate", str(FPS), "-i", str(seq / "%04d.png"),
         "-filter_complex", fc, "-map", "[v]", *enc])


def captions(scenes, work):
    chunks = []
    for s in scenes:
        timed = [(w, a, b) for w, (a, b) in zip(s["text"].split(), s["words"])]
        chunks += subtitles.chunks(timed, s["start"], max_words=6, max_chars=40)
    subtitles.build(chunks, work / "captions.ass", work / "captions.srt")
    subtitles.karaoke([(w, s["start"] + a, s["start"] + b, s["sec"])
                       for s in scenes for w, (a, b) in zip(s["text"].split(), s["words"])], work / "captions.ass")


def sound_events(scenes, specs):
    events = []
    for s, spec in zip(scenes, specs):
        events.append((s["start"], "impact" if s["first"] else "whoosh"))
        events += [(s["start"] + t, "pop") for t in spec["cues"]]
    return events


def stamp(t):
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--preview", action="store_true", help="فيديو صامت بمدد تقديرية")
    ap.add_argument("--sections", help="عينة من أقسام محددة، مثل 3 أو 2,3")
    ap.add_argument("--narration", action="store_true", help="اكتب نص كل قسم ثم توقف")
    a = ap.parse_args()
    ep = Path(a.episode).resolve()
    work = ROOT / "output" / ep.stem
    for d in ("voice", "frames", "scenes"):
        (work / d).mkdir(parents=True, exist_ok=True)
    scenes = parse(ep)
    if a.narration:
        for sec in sorted({s["sec"] for s in scenes}):
            text = " ".join(s["text"] for s in scenes if s["sec"] == sec)
            (work / "voice" / f"section-{sec:02d}.txt").write_text(text, encoding="utf-8")
        print("نصوص الأقسام في", work / "voice")
        return
    vis = yaml.safe_load(ep.with_suffix(".visuals.yaml").read_text(encoding="utf-8"))
    assets = ep.parent / "assets" / ep.stem
    clips = {s["n"]: find_asset(assets, s["n"]) for s in scenes}
    missing = [s["n"] for s in scenes if s["kind"] != "STK" and not clips[s["n"]] and s["n"] not in vis]
    if missing:
        raise SystemExit(f"مشاهد بلا تصميم: {missing}")
    if a.sections:
        keep = {int(x) for x in a.sections.split(",")}
        scenes = [s for s in scenes if s["sec"] in keep]
    for i, s in enumerate(scenes):
        s["first"] = i == 0 or s["sec"] != scenes[i - 1]["sec"]
    audios = timeline(scenes, work / "voice", a.preview)

    used = set()
    for s in scenes:
        if s["kind"] == "STK" and not clips[s["n"]]:
            clips[s["n"]] = visuals.fetch_pixabay(s["query"], used)
            if not clips[s["n"]]:
                raise SystemExit(f"لم توجد لقطة للمشهد {s['n']}: {s['query']}")

    spec = []
    length = scenes[-1]["start"] + scenes[-1]["dur"]
    for i, s in enumerate(scenes):
        media = clips[s["n"]] is not None
        spec.append({**s, "fps": FPS, "overlay": media, "wipe": s["first"] and i > 0, "total": length,
                     "visual": vis.get(s["n"]), "cues": [] if media or (vis.get(s["n"]) or {}).get("early") else cues(s, vis.get(s["n"]))})
    (work / "scenes.json").write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["node", str(HERE / "render.js"), str(work / "scenes.json"), str(work / "frames")], check=True)

    parts = []
    for s in scenes:
        out = work / "scenes" / f"{s['n']:03d}.mp4"
        scene_video(s, work / "frames", clips[s["n"]], out)
        parts.append(out)
    (work / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    joined = work / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"), "-c", "copy", str(joined)])
    captions(scenes, work)

    total = sum(s["frames"] for s in scenes) / FPS
    audio.sfx_track(sound_events(scenes, spec), total, work / "sfx.wav")
    bed = next(iter(sorted((ep.parent / "assets" / "ambience").glob("*.mp3"))), None)
    if not bed:
        bed = work / "ambience.wav"
        audio.ambience(total, bed)

    final = work / ("sample.mp4" if a.sections else "preview.mp4" if a.preview else f"{ep.stem}.mp4")
    cmd = ["ffmpeg", "-y", "-i", str(joined)]
    for f in audios:
        cmd += ["-i", str(f)]
    voice_idx = list(range(1, len(audios) + 1))
    sfx_idx = len(audios) + 1
    cmd += ["-i", str(work / "sfx.wav")]
    bed_idx = sfx_idx + 1
    cmd += ["-stream_loop", "-1", "-i", str(bed)]
    fc = f"[0:v]ass={work / 'captions.ass'}:fontsdir={ROOT / 'fonts'}[v];"
    fc += audio.mix_filter(voice_idx, sfx_idx, bed_idx, GAP, total)
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(final)]
    run(cmd)

    thumb = ep.with_suffix(".thumbnail.json")
    if thumb.exists() and not a.sections:
        subprocess.run(["node", str(HERE / "thumbnail.js"), str(thumb), str(work / "thumbnail.jpg")], check=True)

    chapters = []
    for s in scenes:
        if s["first"]:
            chapters.append(f"{stamp(s['start'])} {s['section']}")
    (work / "chapters.txt").write_text("\n".join(chapters) + "\n", encoding="utf-8")
    result = qa.check(final, total)
    text = qa.report(*result)
    (work / "qa.txt").write_text(text, encoding="utf-8")
    print(text + f"جاهز: {final} ({stamp(duration(final))})")
    if result[0]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
