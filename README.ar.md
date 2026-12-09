[![design-system-skills — نظام تصميم موحّد لكل المنصات من مصدر tokens واحد](assets/banner.svg)](assets/banner.svg)

**ملف `tokens.json` واحد هو مصدر الحقيقة لكل قيم التصميم — الألوان والخطوط العربية والمسافات والظلال والحركة — وكل منصة بتتولّد منه تلقائياً: CSS لـ الويب، وXAML لـ WPF، وثيم Dart لـ Flutter. سكيلز لـ OpenCode وClaude Code وCodex CLI وDeepSeek Harness.**

> المجموعة مكتملة (5 سكيلز): `design-tokens` · `web-design-system` · `wpf-design-system` · `mobile-design-system` · الراوتر `design-system`.

[![CI](https://github.com/abduallahJamal/design-system-skills/actions/workflows/validate.yml/badge.svg?label=CI)](https://github.com/abduallahJamal/design-system-skills/actions/workflows/validate.yml) [![Skills](https://img.shields.io/badge/Skills-5-8250DF?style=flat-square)](#السكيلز) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE) [![English Docs](https://img.shields.io/badge/English%20Docs-1E2F83?style=flat-square)](README.md)

**[🇬🇧 English](README.md)** · **🇪🇬 العربية**

---

## 📌 ليه مصدر tokens واحد؟

المنتج اللي عنده موقع وبرنامج WPF وتطبيق موبايل بيبقى عنده ثلاث نسخ من الألوان والخطوط، وبيتباعدوا عن بعض في صمت. تصحيح لون البراند معناه تفتيش يدوي في CSS وXAML وDart.

`design-system-skills` بتحل ده بنيوياً: القيم تعيش **مرة واحدة** (`tokens.json`: مقاييس ← أسماء دلالية ← منصات). غيّر قيمة مرة واحدة، أعد التوليد لكل المنصات، وبوابة التطابق تثبت إن الكل لسه بيوصف نفس التصميم.

## 🧩 السكيلز

| السكيلز | الدور | CLI المرفق | المحرك الحتمي |
| :--- | :--- | :--- | :--- |
| **[`design-tokens`](skills/design-tokens/SKILL.md)** | مخطط التوكنز (ألوان، دلالات، خطوط عربية أولاً، مسافات، انحناءات، ظلال، حركة، وضع ليلي) + البناء | `token_build.py` | حلّال مراجع + تباين WCAG (T2) + تطابق منصات (T3) |
| **[`web-design-system`](skills/web-design-system/SKILL.md)** | التوكنز ← صفحة ستايل جايد ذاتية + مكوّنات ويب (عربي RTL + ليلي) | `build_styleguide.py` | خصائص منطقية (T4) + صفر ألوان صلبة (T5) |
| **[`wpf-design-system`](skills/wpf-design-system/SKILL.md)** | التوكنز ← ResourceDictionaries لـ WPF (نهاري + ليلي) + أستايلات تحكم | `build_wpf.py` | توليد XAML + فحوص سلامة وتطابق |
| **[`mobile-design-system`](skills/mobile-design-system/SKILL.md)** | التوكنز ← ثيم Flutter كامل (`AppColors` + Material 3) | `build_flutter.py` | توليد Dart + فحوص تطابق قيم |
| **الراوتر [`design-system`](skills/design-system/SKILL.md)** | استقبال الطلب (براند/منصات) ← توليد التوكنز ← تشغيل المحولات ← تقرير | `plan_design_system.py` | توليد من قوالب جاهزة مُتحقق منه عبر token_build |

## 🛡️ البوابات (T1–T5)

| البوابة | الفحص | المحرك |
| :--- | :--- | :--- |
| `T1` | سلامة المخطط والمراجع (مفيش `{path}` ناقص أو دائري، المقاييس hex فقط) | `token_build.py` |
| `T2` | تباين WCAG ≥ 4.5 لأزواج النصوص الدلالية، نهاري **و** ليلي | `token_build.py` |
| `T3` | تطابق المنصات — كل لون محلول ظاهر في CSS وXAML وDart | `token_build.py` |
| `T4` | صحة الـ RTL — خصائص منطقية فقط والقسم العربي معكوس صح | فحص الستايل جايد |
| `T5` | صفر hex صلب خارج كتلة التوكنز في كود المكونات | مسح الستايل جايد |

## 🚀 التثبيت

يحتاج `Python 3.9+` فقط (مكتبة قياسية — بلا أي تبعيات):

```
git clone https://github.com/abduallahJamal/design-system-skills.git
cd design-system-skills
.\install.ps1 --target all --scope global
```

## 🧪 تجربة سريعة (براند مثال مرفق)

[`examples/brand-tokens.json`](examples/brand-tokens.json) هوية كاملة («نور»، أخضر مزرق، نهاري + ليلي):

```
python skills/design-tokens/scripts/token_build.py --tokens examples/brand-tokens.json --check
python skills/design-tokens/scripts/token_build.py --tokens examples/brand-tokens.json --out-dir design-tokens-out
python skills/web-design-system/scripts/build_styleguide.py --tokens-css design-tokens-out/tokens.css --tokens examples/brand-tokens.json --out styleguide.html
python skills/wpf-design-system/scripts/build_wpf.py --tokens examples/brand-tokens.json --out-dir Themes
python skills/mobile-design-system/scripts/build_flutter.py --tokens examples/brand-tokens.json --out-dir lib/theme
python scripts/validate.py
```

الستايل جايد مولّد مسبقاً في [`examples/sample-output/styleguide.html`](examples/sample-output/styleguide.html) — افتحه مباشرة لتشوف النظام (فيه زر الوضع الليلي وقسم عربي RTL).

## 📂 هيكل الريبو

```
design-system-skills/
├── skills/design-tokens/              # الموجة 1: SKILL.md + scripts/token_build.py
├── skills/web-design-system/          # الموجة 1: SKILL.md + scripts/build_styleguide.py
├── skills/wpf-design-system/          # الموجة 2: SKILL.md + scripts/build_wpf.py
├── skills/mobile-design-system/       # الموجة 2: SKILL.md + scripts/build_flutter.py
├── skills/design-system/              # الموجة 3 (راوتر): SKILL.md + scripts/plan_design_system.py
├── examples/brand-tokens.json         # براند مثال كامل (نهاري + ليلي)
├── examples/sample-output/styleguide.html
├── .opencode/ .claude/ .agents/ .dsh/  # نسخ متزامنة للمصدر
├── scripts/                           # sync-platforms.py · validate.py
└── install.sh / install.py / install.ps1
```

## 🌍 عربي وإنجليزي أصليان

مكدسات الخطوط عربية أولاً (IBM Plex Sans Arabic ثم IBM Plex Sans ثم Segoe UI)، والستايل جايد فيها قسم عربي RTL معكوس بالكامل، وكل CSS المكونات بخصائص منطقية فتتعرض صح في الاتجاهين. والتوثيق باللغتين.

## 📄 الترخيص

[MIT](LICENSE) — نفس تنسيق `book-studio-skills` و`doc-pack-audit` و`doc-format-skills` و`resurrection-skills`.
