---
name: mobile-design-system
description: "Apply design tokens to Flutter mobile apps: generate AppColors constants and Material 3 ThemeData (light/dark) with typography from token scales, button/input/card themes, a pubspec fonts snippet, and platform touch-target guidance. Use when asked to اعمل ديزاين سيستم فلاتر, لوّن تطبيق الموبايل, or theme a Flutter app from tokens."
---

# `mobile-design-system` — Tokens → Flutter ThemeData

**The generated `app_theme.dart` is the only place Flutter colors/sizes come from: `AppColors` constants + `AppTheme.light()/dark()`. Screens reference the theme — never raw hex values.**

This adapter consumes the same `tokens.json` as web/WPF and emits a complete Material 3 theme: color schemes from semantic tokens, text theme from the type scale (Arabic-first families), and component themes for buttons, inputs and cards — plus the `pubspec.yaml` fonts snippet to register the families.

## 1. When to Use / When Not

| Situation | Use this skill? |
| :--- | :--- |
| Flutter app (Android/iOS) needs a token-driven theme | **Yes** — core case |
| Native Android (Compose) / iOS (SwiftUI) | Roadmap adapters — same tokens.json feeds them later; don't hand-translate values |
| Web | No — `web-design-system` |

## 2. Gates

| Gate | Check |
| :--- | :--- |
| `T3` | Parity: every resolved token color exists as an `AppColors` constant (scales, semantics, dark variants) |
| Touch targets | Generated button theme enforces ≥48dp minimum height (platform guideline, not a token) |
| Structure | Dart emits balanced, compilable-shape code (`AppColors` + `AppTheme.light()/dark()`); full `dart analyze` runs in the consuming app |

Mapping details: [`references/flutter-mapping.md`](references/flutter-mapping.md).

## 3. Procedure

1. **Build tokens first** (`design-tokens`): `token_build.py --tokens brand-tokens.json --check`.
2. **Generate:**
   ```bash
   python3 skills/mobile-design-system/scripts/build_flutter.py \
     --tokens brand-tokens.json --out-dir lib/theme
   ```
   Outputs: `app_theme.dart`, `fonts-snippet.yaml`.
3. **Wire fonts:** put the actual font files under `assets/fonts/`, paste `fonts-snippet.yaml` into `pubspec.yaml` under `flutter:`, run `flutter pub get`.
4. **Apply:** `MaterialApp(theme: AppTheme.light(), darkTheme: AppTheme.dark(), themeMode: ThemeMode.system, ...)`.
5. **Verify:** `flutter analyze` + run one screen per theme; check Arabic text uses the Arabic family and buttons meet 48dp targets.

### Defaults

- Material 3 (`useMaterial3: true`), `ColorScheme` built explicitly from semantic tokens (not `fromSeed`, so parity stays exact)
- TextTheme: body/title/label styles from token size/line-height scales
- Dark theme present iff `dark` semantics exist in tokens.json; otherwise `dark()` mirrors light values

## 4. Report Contract

- Output paths + `AppColors` constant count + dark presence
- Font registration steps quoted (asset paths + pubspec snippet location)
- `flutter analyze` result from the consuming app (or explicit "not run — no Dart SDK here")

## 5. Failure Modes

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| Analyzer: const color errors | Hand-edited generated file | Regenerate; never patch `app_theme.dart` by hand |
| Arabic falls back / tofu boxes | Font files not registered | Follow `fonts-snippet.yaml` exactly (family name must match tokens) |
| Dark theme same as light | No `dark` semantics in tokens.json | Add dark semantics (design-tokens schema) and regenerate |
| Buttons feel small | Minimum size overridden locally | Keep the generated 48dp `minimumSize`; override padding via tokens, not per-widget |
