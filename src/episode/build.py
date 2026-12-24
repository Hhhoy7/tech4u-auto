"""إنتاج حلقة يدوية: python src/episode/build.py content/episodes/01-ai-tools.md [--preview]

الصوت: ملف لكل قسم في output/<الحلقة>/voice/section-01.mp3 ... (--narration يكتب نص كل قسم).
--preview يبني فيديو صامتاً بمدد تقديرية دون أي صوت.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ROOT, run, duration
import subtitles, visuals
from parse import parse

W, H, FPS, GAP = 1920, 1080, 30, 0.35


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


def timeline(scenes, voice_dir, preview):
    audios = []
    for sec in sorted({s["sec"] for s in scenes}):
        rows = [s for s in scenes if s["sec"] == sec]
        if preview:
            durs = [max(2.8, len(r["text"].split()) * 60 / 140) for r in rows]
        else:
            f = voice_dir / f"section-{sec:02d}.mp3"
            if not f.exists():
                raise SystemExit(f"الصوت ناقص: {f}")
            durs = split(rows, duration(f), silences(f))
            audios.append(f)
            durs[-1] += GAP
        for r, d in zip(rows, durs):
            r["dur"] = d
    t = 0.0
    for s in scenes:
        s["start"] = t
        t += s["dur"]
        s["frames"] = round(t * FPS) - round(s["start"] * FPS)
    return audios


def scene_video(s, frames_dir, clip, out):
    enc = ["-frames:v", str(s["frames"]), "-r", str(FPS), "-c:v", "libx264", "-preset", "medium",
           "-crf", "19", "-pix_fmt", "yuv420p", "-an", str(out)]
    seq = frames_dir / f"{s['n']:03d}"
    fade = "fade=t=in:st=0:d=0.2"
    if s["kind"] == "STK":
        fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
              f"eq=brightness=-0.08[b];[b][1:v]overlay=0:0:eof_action=repeat,{fade}[v]")
        run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(clip), "-framerate", str(FPS),
             "-i", str(seq / "%04d.png"), "-filter_complex", fc, "-map", "[v]", *enc])
    else:
        run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", str(seq / "%04d.jpg"),
             "-vf", f"tpad=stop_mode=clone:stop=-1,scale={W}:{H},{fade}", *enc])


def captions(scenes, work):
    chunks = []
    for s in scenes:
        words = s["text"].split()
        total = sum(len(w) + 1 for w in words)
        speak = s["dur"] - 0.15
        t, timed = 0.0, []
        for w in words:
            d = speak * (len(w) + 1) / total
            timed.append((w, t, t + d))
            t += d
        chunks += subtitles.chunks(timed, s["start"], max_words=8, max_chars=50)
    subtitles.build(chunks, work / "captions.ass", work / "captions.srt")


def stamp(t):
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--preview", action="store_true", help="فيديو صامت بمدد تقديرية")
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
    missing = [s["n"] for s in scenes if s["kind"] != "STK" and s["n"] not in vis]
    if missing:
        raise SystemExit(f"مشاهد بلا تصميم: {missing}")
    audios = timeline(scenes, work / "voice", a.preview)

    used, clips = set(), {}
    for s in scenes:
        if s["kind"] == "STK":
            clips[s["n"]] = visuals.fetch_pixabay(s["query"], used)
            if not clips[s["n"]]:
                raise SystemExit(f"لم توجد لقطة للمشهد {s['n']}: {s['query']}")

    spec = [{**s, "fps": FPS, "overlay": s["kind"] == "STK", "visual": vis.get(s["n"])} for s in scenes]
    (work / "scenes.json").write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["node", str(HERE / "render.js"), str(work / "scenes.json"), str(work / "frames")], check=True)

    parts = []
    for s in scenes:
        out = work / "scenes" / f"{s['n']:03d}.mp4"
        scene_video(s, work / "frames", clips.get(s["n"]), out)
        parts.append(out)
    (work / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    joined = work / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"), "-c", "copy", str(joined)])
    captions(scenes, work)

    final = work / ("preview.mp4" if a.preview else f"{ep.stem}.mp4")
    cmd = ["ffmpeg", "-y", "-i", str(joined)]
    fc = f"[0:v]ass={work / 'captions.ass'}:fontsdir={ROOT / 'fonts'}[v]"
    if audios:
        for f in audios:
            cmd += ["-i", str(f)]
        pads = "".join(f"[{i}:a]aresample=48000,apad=pad_dur={GAP}[a{i}];" for i in range(1, len(audios) + 1))
        chain = "".join(f"[a{i}]" for i in range(1, len(audios) + 1))
        fc += f";{pads}{chain}concat=n={len(audios)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
        cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-filter_complex", fc, "-map", "[v]"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(final)]
    run(cmd)

    thumb = ep.with_suffix(".thumbnail.json")
    if thumb.exists():
        subprocess.run(["node", str(HERE / "thumbnail.js"), str(thumb), str(work / "thumbnail.jpg")], check=True)

    chapters = []
    for s in scenes:
        if s["n"] == 1 or s["sec"] != scenes[s["n"] - 2]["sec"]:
            chapters.append(f"{stamp(s['start'])} {s['section']}")
    (work / "chapters.txt").write_text("\n".join(chapters) + "\n", encoding="utf-8")
    print(f"جاهز: {final} ({stamp(duration(final))})")


if __name__ == "__main__":
    main()
