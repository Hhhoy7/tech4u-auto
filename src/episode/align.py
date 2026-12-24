"""توقيت كل كلمة من نص التعليق.

ElevenLabs يرجع مع كل توليد صوتي قائمة words (text/start/end) دون أي رصيد إضافي.
تُحفظ بجانب الصوت باسم section-NN.words.json، وهنا نطابقها مع كلمات جدول المشاهد.
"""
import difflib, json, re
from pathlib import Path

MARKS = re.compile(r"[\u064b-\u065f\u0670\u0640]")


def norm(word):
    w = MARKS.sub("", word.lower())
    w = w.translate(str.maketrans("أإآةى", "اااهي"))
    return re.sub(r"[^\w]", "", w)


def fit(words, heard, total):
    """يعطي (بداية، نهاية) لكل كلمة؛ غير المطابَقة تُوزَّع بين أقرب كلمتين مطابَقتين حسب طولها."""
    a, b = [norm(w) for w in words], [norm(w[0]) for w in heard]
    times = [None] * len(words)
    for i, j, n in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_matching_blocks():
        for k in range(n):
            times[i + k] = (heard[j + k][1], heard[j + k][2])
    matched = sum(t is not None for t in times) / max(1, len(words))
    i = 0
    while i < len(words):
        if times[i] is None:
            j = i
            while j < len(words) and times[j] is None:
                j += 1
            lo = times[i - 1][1] if i else 0.0
            hi = times[j][0] if j < len(words) else total
            chars = [len(w) + 1 for w in words[i:j]]
            t = lo
            for k, c in zip(range(i, j), chars):
                d = max(0.0, hi - lo) * c / sum(chars)
                times[k] = (t, t + d)
                t += d
            i = j
        else:
            i += 1
    return times, matched


def align(audio, words, total):
    """أزمنة كلمات النص داخل ملف الصوت، أو None ليقدّرها build.py من الوقفات."""
    source = Path(audio).with_suffix(".words.json")
    if not source.exists():
        print(f"  ! لا يوجد {source.name} — سأقدّر التوقيت")
        return None
    heard = [(w["text"], w["start"], w["end"]) for w in json.loads(source.read_text(encoding="utf-8"))
             if w.get("type", "word") == "word"]
    times, matched = fit(words, heard, total)
    if matched < 0.6:
        print(f"  ! طابقت {matched:.0%} فقط من كلمات {source.name} — سأقدّر التوقيت")
        return None
    print(f"  {Path(audio).name}: طابقت {matched:.0%} من الكلمات")
    return times
