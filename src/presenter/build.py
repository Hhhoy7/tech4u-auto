"""يحوّل تصوير الجوال (وأنت تتكلم) إلى فيديو عمودي ممنتج.
  python3 src/presenter/build.py لقطة.mp4 نص.txt [--green] [--words words.json] [--out ناتج.mp4]
كل سطر في النص = لقطة. في أوله اختيارياً: [عنوان: ...] أو [صورة: مسار صورة أو فيديو].
words.json اختياري: [{text,start,end}] بزمن اللقطة الأصلية؛ دونه يُقدَّر توقيت الكلمات من فترات الكلام."""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from common import run, duration
from subtitles import _t

FPS, W, H = 30, 1080, 1920


def speech(path, total, min_pause=0.45, pad=0.12):
    """فترات الكلام بعد حذف السكتات الطويلة."""
    log = subprocess.run(["ffmpeg", "-nostdin", "-i", str(path), "-af", f"silencedetect=n=-32dB:d={min_pause}",
                          "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)] + [total]
    keep, t = [], 0.0
    for s, e in zip(starts, ends):
        if s - t > 0.15:
            keep.append((max(0, t - pad), min(total, s + pad)))
        t = e
    if total - t > 0.15:
        keep.append((max(0, t - pad), total))
    return keep or [(0, total)]


def parse(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"\[(عنوان|صورة):\s*(.+?)\]\s*", line)
        kind, arg = (m.group(1), m.group(2)) if m else (None, None)
        out.append({"kind": kind, "arg": arg, "words": line[m.end() if m else 0:].split()})
    return [x for x in out if x["words"]]


def timed(lines, keep, words_file):
    """[(كلمة، بداية، نهاية، رقم السطر)] بزمن الفيديو بعد القص."""
    flat = [(w, i) for i, ln in enumerate(lines) for w in ln["words"]]
    total = sum(b - a for a, b in keep)
    if words_file:
        src = json.loads(Path(words_file).read_text(encoding="utf-8"))
        if len(src) != len(flat):
            sys.exit(f"عدد كلمات التوقيت {len(src)} لا يطابق النص {len(flat)}")

        def remap(t):
            done = 0.0
            for a, b in keep:
                if t < b:
                    return done + max(0, t - a)
                done += b - a
            return total
        return [(w, remap(s["start"]), remap(s["end"]), i) for (w, i), s in zip(flat, src)]
    weight = [len(re.sub(r"[\u064B-\u0652\W]", "", w)) + 1.5 for w, _ in flat]
    out, t = [], 0.0
    for (w, i), k in zip(flat, weight):
        d = total * k / sum(weight)
        out.append((w, t, t + d, i))
        t += d
    return out


def ass(words, lines, spans, path):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,Tajawal,86,&H00FFFFFF,&H000000FF,&H00101010,&H90000000,-1,0,0,0,100,100,0,0,1,7,3,2,70,70,330,-1
Style: Title,Tajawal,96,&H00201000,&H000000FF,&H0042B9F5,&H0042B9F5,-1,0,0,0,100,100,0,0,3,18,0,8,60,60,190,-1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    ev, group = [], []
    for k, w in enumerate(words):
        group.append(w)
        nxt = words[k + 1] if k + 1 < len(words) else None
        if not nxt or nxt[3] != w[3] or len(group) >= 4 or w[0][-1] in "،.؟!:":
            for j, (_, a, b, _) in enumerate(group):
                end = group[j + 1][1] if j + 1 < len(group) else b
                text = " ".join(f"{{\\c&H42B9F5&}}{x[0]}{{\\c&HFFFFFF&}}" if n == j else x[0]
                                for n, x in enumerate(group))
                ev.append(f"Dialogue: 0,{_t(a)},{_t(end)},Cap,,0,0,0,,{text}")
            group = []
    for ln, (a, b) in zip(lines, spans):
        if ln["kind"] == "عنوان":
            ev.append(f"Dialogue: 1,{_t(a / FPS)},{_t(b / FPS)},Title,,0,0,0,,"
                      f"{{\\fscx60\\fscy60\\t(0,160,\\fscx100\\fscy100)}}{ln['arg']}")
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video"), p.add_argument("script")
    p.add_argument("--words"), p.add_argument("--out"), p.add_argument("--green", action="store_true")
    a = p.parse_args()
    video, lines = Path(a.video), parse(a.script)
    total = duration(video)
    keep = speech(video, total)
    words = timed(lines, keep, a.words)
    out = Path(a.out) if a.out else ROOT / "output" / "presenter" / (video.stem + "-edit.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cut = tmp / "cut.mp4"
        sel = "+".join(f"between(t,{s:.3f},{e:.3f})" for s, e in keep)
        fit = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        vf = f"[0:v]fps={FPS},select='{sel}',setpts=N/{FPS}/TB,{fit}[v]"
        if a.green:
            vf = (f"[0:v]fps={FPS},select='{sel}',setpts=N/{FPS}/TB,{fit},chromakey=0x00FF00:0.16:0.08[k];"
                  f"gradients=s={W}x{H}:r={FPS}:c0=0x0b1742:c1=0x5b2a86:speed=0.01[bg];[bg][k]overlay=shortest=1[v]")
        af = (f"[0:a]aselect='{sel}',asetpts=N/SR/TB,highpass=f=80,afftdn=nf=-28,"
              "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
        run(["ffmpeg", "-y", "-i", str(video), "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]",
             "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(cut)])
        frames = round(duration(cut) * FPS)
        first = [next(w[1] for w in words if w[3] == i) for i in range(len(lines))]
        edges = [0] + [min(frames, round(t * FPS)) for t in first[1:]] + [frames]
        spans = list(zip(edges, edges[1:]))
        inputs, parts = ["-i", str(cut)], []
        for i, (ln, (s, e)) in enumerate(zip(lines, spans)):
            base = f"[0:v]trim=start_frame={s}:end_frame={e},setpts=PTS-STARTPTS"
            if ln["kind"] == "صورة":
                media = Path(ln["arg"])
                if not media.is_absolute():
                    media = Path(a.script).resolve().parent / media
                still = media.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
                inputs += (["-loop", "1"] if still else ["-stream_loop", "-1"]) + ["-i", str(media)]
                n = inputs.count("-i") - 1
                half = f"scale={W}:{H // 2}:force_original_aspect_ratio=increase,crop={W}:{H // 2}"
                parts.append(f"[{n}:v]fps={FPS},{half},trim=end_frame={e - s},setpts=PTS-STARTPTS[m{i}]")
                parts.append(f"{base},crop={W}:{H // 2}:0:{H // 6}[p{i}]")
                parts.append(f"[m{i}][p{i}]vstack,setsar=1[s{i}]")
            else:  # تبديل بين لقطة واسعة ومقرّبة عند كل قطع
                z = 1.0 if i % 2 == 0 else 1.14
                parts.append(f"{base},scale={int(W * z) // 2 * 2}:{int(H * z) // 2 * 2},"
                             f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/3,setsar=1[s{i}]")
        subs = tmp / "caps.ass"
        ass(words, lines, spans, subs)
        chain = "".join(f"[s{i}]" for i in range(len(lines)))
        parts.append(f"{chain}concat=n={len(lines)}:v=1:a=0,ass={subs}:fontsdir={ROOT / 'fonts'}[v]")
        run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(parts), "-map", "[v]", "-map", "0:a",
             "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "copy",
             "-movflags", "+faststart", str(out)])
    print(f"جاهز {out} ({duration(out):.1f}ث، حُذف {total - sum(e - s for s, e in keep):.1f}ث سكتات)")


if __name__ == "__main__":
    main()
