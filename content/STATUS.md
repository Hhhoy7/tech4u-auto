# حالة المشروع (2026-12-24)

## القرارات
- الإنتاج داخل جلسة Claude: الجلسة تكتب السيناريو، وتولّد الصوت من موصل ElevenLabs، وتركّب الفيديو بـ ffmpeg، وصاحب القناة يرفعه بنفسه من YouTube Studio.
- صاحب القناة لا يريد تصوير الشاشة. يريد نتيجة احترافية بأقل تدخل.
- اللغة: فصحى مبسّطة فقط (جُرّبت اللهجات ولم تنجح).
- لا يُصرف رصيد ElevenLabs دون موافقة.

## الصوت
- صوت صاحب القناة المستنسخ في ElevenLabs (خطة Starter): voice_id = `xizQ9h32kkCIIB3u40eA`، النموذج `eleven_multilingual_v2`.
- تأكّد من وجوده بقائمة أصوات الحساب قبل الاستخدام. لم يؤكد صاحبه بعد أنه راضٍ عن عيّنة الفصحى.

## اللقطات
- Pexels أوقف إصدار المفاتيح. البديل Pixabay عبر متغير البيئة `PIXABAY_API_KEY` (يدعمه `src/visuals.py`).

## أدوات الإنتاج (جاهزة، `src/episode/`)
- `python3 src/episode/build.py content/episodes/01-ai-tools.md --preview` يبني معاينة صامتة.
- `--narration` يكتب نص كل قسم في `output/01-ai-tools/voice/section-NN.txt`. يُولَّد لكل نص ملف `section-NN.mp3` بالاسم نفسه، ثم يُشغَّل الأمر دون خيارات.
- الناتج في `output/01-ai-tools/`: الفيديو، `captions.srt`، `chapters.txt`، `thumbnail.jpg`.
- تصميم المشاهد: `content/episodes/01-ai-tools.visuals.yaml`. مشاهد REC رسوم تحمل علامة «رسم توضيحي».
- يتطلب: `pip install -r requirements.txt` وNode مع playwright و`PIXABAY_API_KEY`.

## التالي
1. مراجعة صاحب القناة للمعاينة الصامتة.
2. توليد التعليق بعد موافقته على الرصيد (نحو 2,300 للمحاولة الواحدة) وتركيب الفيديو.
3. تحديث الفصول والمدة في ملف الحلقة من `chapters.txt`.
4. بعد نجاح أول فيديو: بحث جدولة أسبوعية.

## معلّق
- `daily.yml` على main يفشل بسبب قفل فوترة GitHub. إن فُتح القفل ووُجدت مفاتيح فسيرفع يومياً بصوت `config.yaml` القديم.
