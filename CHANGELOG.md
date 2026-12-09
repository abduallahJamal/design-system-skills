# Changelog

All notable changes to `design-system-skills` are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning is SemVer.

## [Unreleased]

### Added (Wave 3 — 2026-12-09)
- `design-system` router skill: intake (brand name, preset/color, platforms, Arabic, dark mode) → scaffold `tokens.json` via `scripts/plan_design_system.py` (teal/navy/plum presets, optional `--primary600` override) → token gates → platform adapters → evidence report. Suite complete: 5 skills.

### Roadmap
- Native adapters (SwiftUI / Jetpack Compose) feeding from the same tokens.json — no schema change needed.

### Added (Wave 2 — 2026-12-09)
- `wpf-design-system` skill: tokens → `Theme.xaml`/`Theme.Dark.xaml` ResourceDictionaries (scale + semantic brushes, font families/sizes, corner radii) with implicit Window/Button/TextBox/Label/DataGridColumnHeader styles referencing resources only, plus App.xaml integration guide.
- `mobile-design-system` skill: tokens → Flutter `app_theme.dart` (`AppColors` incl. dark variants, Material 3 `AppTheme.light()/dark()`, 48dp button minimum) + `fonts-snippet.yaml` for pubspec registration.

## [1.0.0] — 2026-12-09 (Wave 1)

### Added
- `design-tokens` skill: tokens.json schema (color scales, semantic aliases with `{path}` references, Arabic-first typography, spacing/radius/shadow/motion, dark semantics) with a stdlib builder generating `tokens.css`, `tailwind.css`, `Theme.xaml`/`Theme.Dark.xaml`, `app_theme.dart`, resolved JSON and a build report. Gates: schema/reference validity (T1), WCAG contrast AA in light+dark (T2), cross-platform color parity (T3).
- `web-design-system` skill: self-contained `styleguide.html` generator (swatches, buttons, forms, cards, badges, alerts, table, typography) with dark-mode toggle and an Arabic RTL section; logical-properties-only component CSS (T4) and zero-hardcoded-hex scan (T5).
- Example brand tokens (`examples/brand-tokens.json`, teal "Noor" identity with dark semantics) and a committed generated styleguide under `examples/sample-output/`.
- Suite infrastructure mirroring sibling suites: canonical `skills/` tree, synchronized harness mirrors, `install.{sh,ps1,py}`, deterministic `scripts/validate.py` CI gate, bilingual READMEs, MIT license.
