# قالب تقرير فعالية

فيديو طولي 1080×1920 لتويتر والريلز وتيك توك: لقطات مثبّتة بألوان موحدة، تعليق صوتي،
موسيقى تنخفض تلقائيًا تحت الكلام، عناوين قليلة، وشاشة ختام.

المتطلبات: `ffmpeg` مع vidstab، و Python 3، و Node مع Playwright. الخطوط مرفقة.

## تقرير جديد

```bash
cp -r event-report-template/starter my-event        # 1. انسخ المشروع الفارغ
#                                                     2. ضع المقاطع في my-event/raw
B=event-report-template/build.py
python3 $B my-event --sheets                        # 3. صور مصغرة لاختيار اللقطات
#                                                     4. ضع voice.mp3 و music.mp3 في my-event/audio
python3 $B my-event --pauses                        # 5. أماكن الوقفات في التعليق
#                                                     6. عدّل my-event/report.json
python3 $B my-event --check                         # 7. فحص الإعدادات
python3 $B my-event --draft                         # 8. معاينة سريعة
python3 $B my-event                                 # 9. النسخة النهائية في my-event/output
```

لتجربة نسخة أخرى من نفس المشروع: `--config report_other.json` (غيّر `name` داخلها).

اللقطات تُحفظ في `work/`، فتعديل العناوين أو الصوت لا يعيد معالجتها.

## report.json

كل الأوقات بالثواني. `at` و `until` على خط الفيديو النهائي، والباقي داخل الملف المصدر.

| الحقل | المعنى |
|---|---|
| `name`، `duration` | اسم الملف الناتج وطوله |
| `theme` | لون العناوين `accent` ولونا خلفية الختام `bg1` و `bg2` |
| `shots` | اللقطات بالترتيب: `file` و `start` و `dur`، و `"stabilize": false` لإيقاف التثبيت |
| `voice.parts` | أجزاء التعليق: من `from` إلى `to` في الملف، وتبدأ عند `at` |
| `music` | `file` و `start` و `volume`، ويمكن حذفها كاملة |
| `natural` | أصوات من المكان. `"speech": true` لكلام يُسمع بوضوح وتنخفض الموسيقى تحته |
| `titles` | `style`: ‏`title` لاسم الفعالية، `name` لاسم شخص، `label` لسطر صغير (`small` فقط) |
| `end` | شاشة الختام: `at` و `title` و `line1` إلى `line3` |

مثال كامل: [`wamd-alarabiyya/report.json`](../wamd-alarabiyya/report.json).

## البناء المجرّب

1. **افتتاح** (4 ث): أقوى عبارة أو لقطة.
2. **الخبر** (10 ث): ما الفعالية، ولمن.
3. **التفاصيل** (15–18 ث): ما يميزها، مع لقطة تطابق كل معلومة.
4. **صوت من الحدث** (5 ث): جملة كاملة غير مقطوعة.
5. **ختام** (8 ث): جملة أخيرة ثم شاشة الاسم.

التعليق: 60 إلى 75 كلمة فصحى مشكّلة، وكل معلومة من مصدر مؤكد.
