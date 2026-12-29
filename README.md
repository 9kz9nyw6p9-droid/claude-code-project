# claude-code-project

## قالب تقارير الفعاليات

لأي تقرير جديد: [`event-report-template/`](event-report-template/README.md). ملف إعدادات واحد وأمر بناء واحد.

## تقرير إطلاق ديوان «ومض العربية»

تقرير فيديو طولي (1080×1920) عن إطلاق ديوان الأمير الشاعر الراحل بدر بن عبدالمحسن.
كل الملفات داخل `wamd-alarabiyya/`.

| الملف | الوصف |
|---|---|
| **`videos/wamd_final.mp4`** | **النسخة المعتمدة**، راوي سعودي بالفصحى |
| `videos/wamd_gemini.mp4` | نسخة بتعليق Gemini، للمراجعة. إعداداتها في `report_gemini.json` وصوتها `v3/voice.mp3` |
| `report.json` | إعدادات النسخة المعتمدة بصيغة القالب |
| `videos/wamd_v2_A_fusha.mp4` | النسخة الثانية، راوي فصحى وثائقي |
| `videos/wamd_alarabiyya_v1.mp4` | النسخة الأولى، بنص كامل على الشاشة |
| `v2/A.mp3`، `v2/B.mp3`، `vo.mp3` | تسجيلات التعليق (ElevenLabs) |
| `mus.mp3` | الموسيقى (ElevenLabs) |

### إعادة بناء النسخة المعتمدة

```bash
python3 event-report-template/build.py wamd-alarabiyya   # الناتج في wamd-alarabiyya/output/
```

المقاطع الخام توضع أولًا في `wamd-alarabiyya/raw/`.

### إعادة بناء النسخ القديمة

تحتاج `ffmpeg` (مع vidstab) و Python 3 و Node مع Playwright. المقاطع الخام ليست في المستودع:
ضعها في `wamd-alarabiyya/raw/` بأسمائها الأصلية (`IMG_5451.MOV` ...).

```bash
cd wamd-alarabiyya
mkdir -p raw seg cap v2/seg v2/cap fonts
(cd fonts && npm pack @fontsource/aref-ruqaa@6.0.0 @fontsource/ibm-plex-sans-arabic@6.0.0 \
  && for t in *.tgz; do mkdir -p "${t%.tgz}"; tar xzf "$t" -C "${t%.tgz}"; done)
python3 build.py       # لقطات النسخة الأولى والنسخة B
python3 b2.py          # لقطات النسخة A
node cap.js            # نصوص النسخة الأولى
node cap2.js           # عناوين النسخة الثانية
python3 fin.py         # النسخة الأولى
python3 fin2.py A      # النسخة A
python3 fin2.py B      # النسخة B
```

`tr.py` أداة تفريغ صوتي (openai-whisper) استُخدمت لفحص النطق.
