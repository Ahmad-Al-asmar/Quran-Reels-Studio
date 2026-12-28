# استوديو ريلز القرآن | Quran Reels Studio

أداة مفتوحة المصدر لإنتاج ومونتاج فيديوهات **الريلز القرآنية (9:16 • 1080×1920)** تلقائياً بأسلوب سينمائي هادئ، مع واجهة استوديو تفاعلية بملء الشاشة (`100vh`) ودعم كامل للغة العربية والتشكيل عبر `HarfBuzz`.

> **Pure Python Standard Library + FFmpeg** — No external `pip` packages required!

---

## لقطات من الاستوديو (Screenshots)

### 1. الواجهة الرئيسية — ثيم أوّاب داكن (OLED)
معاينة هاتف حيّة (`9:16`) مع ترجمة الآية، وبطاقات مشاهد متوازنة، وشريط زمني تفاعلي من 3 مسارات، وشريط أدوات مبسّط من 4 أيقونات.

![الواجهة الرئيسية - داكن OLED](docs/screenshots/studio-dark.png)

### 2. الواجهة الرئيسية — ثيم أوّاب فاتح (Sage & Parchment)
نفس الوضوح والهدوء بالوضع الفاتح مع بقاء شاشة المعاينة داكنة لرؤية واقعية للنص القرآني الأبيض.

![الواجهة الرئيسية - فاتح](docs/screenshots/studio-light.png)

### 3. معرض الخطوط الحي (15+ خط عربي مفتوح المصدر SIL OFL)
مرّر المؤشر فوق أي خط لمعاينة الآية الفعلية فوراً على شاشة الهاتف، مع إمكانية تنزيل خطوط إضافية بنقرة واحدة.

![معرض الخطوط الحي](docs/screenshots/fonts-gallery.png)

### 4. الصوت والتلاوة الموحّدة
اختيار القارئ أو التسجيل الخاص والأصوات المحيطية في درج واحد، مع ضبط إزاحة التوقيت ومستوى الخلفية من اللوحة الجانبية.

![درج الصوت الموحّد](docs/screenshots/audio-unified.png)

### 5. الجولة التعريفية التفاعلية (Guided Tour)
شرح خطوة بخطوة لكل مناطق الاستوديو باللغات الأربع (`AR` / `EN` / `FR` / `TR`).

![الجولة التعريفية التفاعلية](docs/screenshots/guided-tour.png)

---

## المميزات الرئيسية (Features)

- **واجهة استوديو ثابتة (100vh RTL Studio Workspace):**
  - معاينة هاتف حيّة (`9:16`) تبقى ظاهرة طوال الوقت مع تشغيل فعلي لفيديو الخلفية.
  - زر **«معاينة صافية»** لإخفاء عناصر Reels الوهمية ورؤية الشكل النهائي للتصدير.
  - **تحرير مباشر** للنص على شاشة الهاتف أو عبر بطاقات المشاهد القابلة لإعادة الترتيب بالسحب والإفلات.
  - **شريط زمني مصغّر تفاعلي (3 مسارات):** الفيديو، النص (تمرير أفقي)، والصوت — مع مؤشر تشغيل (Playhead) يدعم النقر والسحب.
  - **خصائص سياقية (Inspector):** تتبدل تلقائياً بين النص (التنسيق / الحركة / التأثيرات)، الخلفية، والصوت.
  - **وضع المطور (JSON Modal):** لإدارة `reel_config.json` مباشرة مع دعم التراجع/الإعادة (`Ctrl+Z` / `Ctrl+Y`) والحفظ التلقائي.
- **دعم متعدد اللغات والثيمات (Multi-Language & Awwab Identity Themes):**
  - مبدّل ثيمات فوري مستوحى من الهوية البصرية لـ [أوّاب (Awwab)](https://awwab.site/): **داكن (OLED)** و**فاتح (Sage & Parchment)**.
  - مبدّل فوري للغة الواجهة بين **العربية (`AR` - RTL)** و**الإنجليزية (`EN` - LTR)** و**الفرنسية (`FR` - LTR)** و**التركية (`TR` - LTR)** مع عكس اتجاه التخطيط والشريط الزمني تلقائياً.
  - طبقة ترجمة اختيارية للآيات **داخل الفيديو** (معاينة حيّة + دمج مباشر عبر `ASS`) بـ **8 لغات** موثوقة من `Quran.com API v4`: الإنجليزية، الفرنسية، التركية، الأردية، الإندونيسية، الإسبانية، الألمانية، والروسية.
- **مزامنة قرآنية ذكية وتقسيم متوازن للعبارات:**
  - جلب نص الآيات بالرسم العثماني وتوقيتاتها من `api.quran.com` وتوزيعها بعبارات متوازنة دون كلمات يتيمة أو فصل لحروف الجر.
  - دعم عدة قرّاء عبر `everyayah.com` و`mp3quran.net`، بالإضافة إلى دعم **التسجيلات الصوتية الخاصة** مع إزاحة التوقيت.
- **اكتشاف تلقائي ومكتبة خطوط موسّعة (15+ خط SIL OFL):**
  - يضم المستودع **15 ملف خط عربي مفتوح المصدر** جاهزاً للاستخدام، مع **معرض خطوط حيّ** يعرض الآية الفعلية أثناء تمرير المؤشر.
  - قسم **«خطوط إضافية للتنزيل (SIL OFL)»** داخل درج الخطوط لتنزيل خطوط إضافية بنقرة واحدة مباشرة إلى `fonts/`.
  - **جولة تعريفية تفاعلية (Guided Tour):** تشرح جميع مناطق الاستوديو خطوة بخطوة بـ 4 لغات، وتعمل تلقائياً عند أول زيارة أو عبر زر **«? جولة»** في الشريط العلوي.
  - مكتبة فيديو ببحث وفلاتر ذكية وتشغيل تلقائي عند التمرير (`Hover Auto-Play`) ومونتاج متعدد المقاطع بانتقالات ناعمة (`Fade` / `Crossfade`).
- **تسريع الرندرة تلقائياً:** يستخدم `h264_nvenc` (NVIDIA GPU) إن توفر، وينتقل تلقائياً إلى `libx264` على المعالج (CPU).
- **متوافق مع الأنظمة الثلاثة:** Windows / macOS / Linux.

---

## المتطلبات (Requirements)

1. **Python 3.10+** (لا يحتاج أي حزم `pip` خارجية).
2. **FFmpeg & ffprobe** مضافين إلى `PATH` مع دعم `libass` و`harfbuzz` للغة العربية:
   - **Windows:** `winget install Gyan.FFmpeg`
   - **macOS:** `brew install ffmpeg`
   - **Linux (Ubuntu/Debian):** `sudo apt install ffmpeg libass-dev`

---

## التشغيل السريع (Quick Start)

### 1. استنساخ المستودع وتجهيز الإعدادات
```bash
git clone https://github.com/Ahmad-Al-asmar/Quran-Reels-Studio.git
cd Quran-Reels-Studio
cp reel_config.example.json reel_config.json
```

### 2. إضافة ملفاتك الخاصة (اختياري)
يتم إنشاء المجلدات تلقائياً عند أول تشغيل:
- ضع خلفيات الفيديو (`.mp4` / `.mov`) داخل `Assets/videos/Downloaded Videos/`
- ضع أصوات الطبيعة/المطر (`.mp3` / `.wav`) داخل `Assets/Background Audio/`
- ضع تسجيلاتك الصوتية الخاصة داخل `Assets/audio/my_recordings/`
- ضع أي خطوط عربية إضافية (`.ttf` / `.otf`) داخل `fonts/`

### 3. تشغيل الاستوديو

#### أ) كـ تطبيق سطح مكتب مستقل (موصى به — بلا تبويبات متصفح)
يُشغّل السيرفر المحلي تلقائياً ويغلقه عند إغلاق النافذة (يدعم `pywebview` إن كان مثبّتاً، أو وضع `--app` عبر Brave / Edge / Chrome / Chromium تلقائياً دون أي مكتبات إضافية):
- **Windows:** شغّل `Start_Desktop_App.bat` (أو أنشئ له اختصاراً على سطح المكتب).
- **macOS / Linux:**
  ```bash
  chmod +x start_desktop_app.sh && ./start_desktop_app.sh
  ```
- *(اختياري لنافذة أصلية عبر WebView2/WebKit):* `pip install pywebview` ثم `python desktop_app.py`

#### ب) داخل المتصفح العادي
- **Windows:** شغّل `Start_Studio.bat`.
- **macOS / Linux:**
  ```bash
  chmod +x start_studio.sh && ./start_studio.sh
  ```
- أو يدوياً في أي نظام:
  ```bash
  python local_bridge.py
  ```
ثم افتح المتصفح على `http://localhost:8000` واضغط **«تصدير الريلز»**.

---

## هيكل المشروع (Project Structure)

```text
Quran-Reels-Studio/
├── desktop_app.py            # Standalone desktop app wrapper (pywebview / Chromium --app)
├── Start_Desktop_App.bat     # Windows desktop app launcher (no console)
├── start_desktop_app.sh      # macOS / Linux desktop app launcher
├── Start_Studio.bat          # Windows browser launcher
├── start_studio.sh           # macOS / Linux browser launcher
├── system_design.html        # 100vh Studio Workspace UI (Awwab Dark/Light, AR/EN/FR/TR)
├── local_bridge.py           # Local HTTP API & async render server
├── generate_reel.py          # FFmpeg reel generation pipeline (CLI)
├── reel_config.example.json  # Clean starter config template
├── core/                     # Quran API, segmenter, ASS subtitles, video engine
├── scanners/                 # Auto-discovery scanners (fonts, videos, audio, recordings)
└── fonts/                    # 15 bundled SIL OFL Arabic fonts
```

---

## ملاحظة حول الخطوط (Font Licenses)

يضم المستودع فقط الخطوط مفتوحة المصدر المرخصة تحت **SIL Open Font License (OFL)** (15 ملف خط):
- **Aref Ruqaa** (`ArefRuqaa-Regular.ttf`, `ArefRuqaa-Bold.ttf`) — رقعة
- **Amiri & Amiri Quran** (`Amiri-Regular.ttf`, `Amiri-Bold.ttf`, `AmiriQuran-Regular.ttf`) — نسخ ورسم مصحف
- **Scheherazade New** (`ScheherazadeNew-Regular.ttf`, `ScheherazadeNew-Bold.ttf`) — نسخ قرآني واضح
- **Lateef** (`Lateef-Regular.ttf`) — نسخ انسيابي هادئ
- **Harmattan** (`Harmattan-Regular.ttf`) — نسخ واسع مريح
- **Gulzar** (`Gulzar-Regular.ttf`) — نسخ مخطوطات فاخر
- **Mirza** (`Mirza-Regular.ttf`, `Mirza-Bold.ttf`) — خط يدوي دافئ
- **Katibeh** (`Katibeh-Regular.ttf`) — مخطوطة شرقية
- **Rakkas** (`Rakkas-Regular.ttf`) — عريض سينمائي
- **Alkalami** (`Alkalami-Regular.ttf`) — خط قصب تراثي

كما يمكنك تنزيل خطوط **SIL OFL** إضافية بنقرة واحدة من داخل درج الخطوط (`Aref Ruqaa Ink`، `Lateef Bold`، `Harmattan Bold`، `Lalezar`، `IBM Plex Sans Arabic`، `Tajawal`، `Almarai`)، أو وضع أي خطوط عربية تملك رخصتها داخل `fonts/` لتظهر تلقائياً.

*(ملاحظة: خط **KFGQPC Uthmanic Script Hafs** غير مُدمج داخل المستودع لاختلاف شروط ترخيصه عن MIT/OFL؛ يوفّر الاستوديو رابطاً مباشراً لتحميله من [مجمع الملك فهد](https://qurancomplex.gov.sa/) عند الحاجة.)*

---

## المصادر والشكر (Credits)

- النصوص القرآنية وتوقيتات الكلمات: [Quran.com API v4](https://api.quran.com/)
- ملفات التلاوات الصوتية: [EveryAyah](https://everyayah.com/) و [MP3Quran](https://mp3quran.net/)
- معالجة الفيديو والخطوط العربية: [FFmpeg](https://ffmpeg.org/) و [libass / HarfBuzz](https://github.com/libass/libass)

> تنويه: حقوق التلاوات الصوتية تعود للقرّاء والمصادر الأصلية المذكورة أعلاه. هذا المشروع يوفّر أداة مونتاج وأتمتة برمجية فقط ولا يعيد توزيع أي تسجيلات صوتية أو مقاطع فيديو.

---

## الترخيص (License)

هذا المشروع مرخّص تحت رخصة [MIT License](LICENSE).
