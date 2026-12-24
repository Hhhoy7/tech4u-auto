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

## اختيار الأدوات (24-12-2026، مع صاحب القناة)
1. الصوت: ElevenLabs.
2. الصور: موصل ElevenLabs الكامل (مربوط). لقطات الفيديو المولّدة: Google Flow يدوياً باشتراك Gemini Pro، ويرفعها صاحب القناة.
3. اللقطات الجاهزة: Pixabay (لا اشتراك لقطات).
4. المونتاج: أدواتنا في `src/episode/` (CapCut لا يُربط رسمياً).
5. يوتيوب: واجهة YouTube Data API. المشروع `tech4u-youtube` منشور (In production) وله مفتاح OAuth، وصاحب القناة حصل على Refresh token (24-12-2026). القناة موثقة.
   المفاتيح في متغيرات البيئة، ونجح `python3 scripts/check_youtube.py` في جلسة جديدة (القناة: القحطاني-Tech4U). الرفع نفسه لم يُجرَّب.

لا يُصنع فيديو قبل اكتمال الأدوات كلها وطلب صاحب القناة.

## أدوات الإنتاج (`src/episode/`)
- `python3 src/episode/build.py content/episodes/01-ai-tools.md --narration` يكتب نص كل قسم في `output/01-ai-tools/voice/section-NN.txt`.
- لكل قسم ملفان بالاسم نفسه: `section-NN.mp3`، و`section-NN.words.json` (قائمة `words` التي يرجعها `creative_get_flow_run_status` من ElevenLabs، مجاناً).
- لقطات Flow والصور: `content/episodes/assets/01-ai-tools/007.mp4` (رقم المشهد). **لا موسيقى** (24-12-2026). أصوات خلفية غير موسيقية اختيارية: `content/episodes/assets/ambience/*.mp3`. المجلد خارج git.
- البناء يعطي: الفيديو، `captions.srt`، `chapters.txt`، `thumbnail.jpg`، `qa.txt` (فحص تلقائي للسواد والثبات ومستوى الصوت).
- فيه: توقيت العناصر والترجمة على الكلام، تقريب كاميرا، انتقال بين الأقسام، مؤثرات صوتية مولّدة محلياً، خفض صوت الخلفية أثناء الكلام.
- Shorts بعد البناء: `python3 src/episode/shorts.py content/episodes/01-ai-tools.md` (مقطع عمودي لكل قسم، حتى 59 ثانية، دون رفع).
- صوت الخلفية: همس غرفة يُولَّد تلقائياً إن لم يوجد ملف في `assets/ambience/`.
- الاختبار دون رصيد: `python3 tests/test_montage.py`.
- يتطلب: `pip install -r requirements.txt` وNode مع playwright و`PIXABAY_API_KEY`.

## التالي
1. الأدوات الخمس جاهزة. ينتظر طلب صاحب القناة لبدء الحلقة 01، ثم تجربة رفع خاص.
2. بعد اكتمال الأدوات: الحلقة 01 (الصوت بموافقة على الرصيد).
3. جدولة أسبوعية.

## معلّق
- `daily.yml` على main يفشل بسبب قفل فوترة GitHub. إن فُتح القفل ووُجدت مفاتيح فسيرفع يومياً بصوت `config.yaml` القديم.
