# Flutter Mapping — Tokens to Dart

## 1. Naming (matches token_build.py previews)

| Token | Dart constant |
| :--- | :--- |
| `color.brand.500` | `AppColors.brand500` |
| `semantic.primary` | `AppColors.primary` |
| `semantic.on-primary` | `AppColors.onPrimary` |
| `dark.text` | `AppColors.textDark` |

Hex converts `#RRGGBB` → `Color(0xFFRRGGBB)`; `#RGB` expands first; `#AARRGGBB` passes through.

## 2. Theme Assembly

- `ColorScheme.{light,dark}` from semantic tokens: primary/onPrimary/surface/onSurface(text)/error(danger).
- `TextTheme`: bodyLarge=lg, bodyMedium=base, titleLarge=xl semibold, labelLarge=sm semibold — sizes rem×16, heights from lineHeight tokens.
- `ElevatedButtonThemeData`: primary/onPrimary, radius-md shape, **48dp minimum height** (platform touch-target guideline, the one deliberate non-token constant).
- `InputDecorationTheme`/`CardTheme`: radius-md/lg outline/card shapes from tokens.

## 3. Fonts (pubspec)

`fonts-snippet.yaml` declares the primary (first) token family. Steps: add actual `.ttf` files under `assets/fonts/`, paste the snippet under `flutter:`, `flutter pub get`. Arabic-first stacks work unchanged — Flutter picks per-glyph fallbacks from the declared family list order you configure.

## 4. Parity Rule

Every resolved color in tokens.json must appear as an `AppColors` constant — `validate.py` asserts the brand example end-to-end; extend assertions when you add token groups.
