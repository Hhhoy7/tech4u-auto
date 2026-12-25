"""مقاطع Shorts عمودية (1080×1920) من حلقة مبنية: python src/episode/shorts.py content/episodes/01-ai-tools.md

مقطع لكل قسم: يبدأ مع القسم وينتهي عند آخر مشهد يتسع ضمن --max ثانية. --sections 2,3 لأقسام محددة.
الناتج في output/<الحلقة>/shorts/. لا يرفع شيئاً.
"""
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ROOT, run

W, H = 1080, 1920


def pick(scenes, limit, least):
    """[(رقم القسم, عنوانه, البداية, النهاية)] — القص دائماً على حدود المشاهد."""
    out = []
    for sec in sorted({s["sec"] for s in scenes}):
        rows = [s for s in scenes if s["sec"] == sec]
        start = end = rows[0]["start"]
        for s in rows:
            if s["start"] + s["dur"] - start > limit:
                break
            end = s["start"] + s["dur"]
        if end - start >= least:
            out.append((sec, rows[0]["section"], start, end))
    return out


def read_srt(path):
    def sec(t):
        h, m, s = t.replace(",", ".").split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)
    cues = []
    for block in path.read_text(encoding="utf-8").strip().split("\n\n"):
        _, times, *text = block.split("\n")
        a, b = times.split(" --> ")
        cues.append((sec(a), sec(b), " ".join(text)))
    return cues


def ass(title, cues, start, end, path):
    def t(x):
        h, rem = divmod(x, 3600)
        m, s = divmod(rem, 60)
        return f"{int(h)}:{int(m):02d}:{s:05.2f}"
    style = "Style: {},Tajawal,{},{},&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,1,{},70,70,{},-1"
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
             "[V4+ Styles]",
             "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
             "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,"
             "MarginV,Encoding",
             style.format("Title", 84, "&H00FFFFFF", 8, 300),
             style.format("Brand", 46, "&H00EED322", 8, 190),
             style.format("Cap", 76, "&H00FFFFFF", 2, 430), "",
             "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
             f"Dialogue: 0,{t(0)},{t(end - start)},Brand,,0,0,0,,TECH4U",
             f"Dialogue: 0,{t(0)},{t(end - start)},Title,,0,0,0,,{title}"]
    for a, b, text in cues:
        if b > start + 0.05 and a < end - 0.05:
            lines.append(f"Dialogue: 0,{t(max(0, a - start))},{t(min(b, end) - start)},Cap,,0,0,0,,{text}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--sections", help="مثل 2,3 (الافتراضي كل الأقسام)")
    ap.add_argument("--max", type=float, default=59.0, help="أقصى طول بالثواني")
    ap.add_argument("--min", type=float, default=15.0, help="أقل طول بالثواني")
    a = ap.parse_args()
    stem = Path(a.episode).stem
    work = ROOT / "output" / stem
    video, clean = work / f"{stem}.mp4", work / "joined.mp4"
    if not video.exists():
        raise SystemExit(f"ابنِ الحلقة أولاً: {video} غير موجود")
    scenes = json.loads((work / "scenes.json").read_text(encoding="utf-8"))
    picked = pick(scenes, a.max, a.min)
    if a.sections:
        wanted = {int(x) for x in a.sections.split(",")}
        picked = [p for p in picked if p[0] in wanted]
    if not picked:
        raise SystemExit("لا يوجد قسم بالطول المطلوب")
    cues = read_srt(work / "captions.srt")
    out_dir = work / "shorts"
    out_dir.mkdir(exist_ok=True)
    for sec, title, start, end in picked:
        subs = out_dir / f"short-{sec:02d}.ass"
        ass(re.sub(r"[{}\\]", "", title), cues, start, end, subs)
        out = out_dir / f"short-{sec:02d}.mp4"
        # الصورة من joined.mp4 (بلا ترجمة محروقة)، والصوت من الفيديو النهائي
        fc = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
              f"gblur=sigma=30,eq=brightness=-0.12[bg];[b]scale={W}:-2[fg];"
              f"[bg][fg]overlay=0:(H-h)/2,ass={subs}:fontsdir={ROOT / 'fonts'}[v];"
              f"[1:a]afade=t=in:d=0.15,afade=t=out:st={end - start - 0.4:.2f}:d=0.4[au]")
        run(["ffmpeg", "-y", "-ss", f"{start:.3f}", "-i", str(clean), "-ss", f"{start:.3f}", "-i", str(video),
             "-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-t", f"{end - start:.3f}",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
        print(f"{out} ({end - start:.1f} ث) — {title}")


if __name__ == "__main__":
    main()
