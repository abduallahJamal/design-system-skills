---
name: wpf-design-system
description: "Apply design tokens to WPF desktop apps: generate Light/Dark ResourceDictionaries (brushes for every token color, font families, sizes, corner radii) plus implicit styles for Window/Button/TextBox/Label/DataGrid headers and an App.xaml merge guide. Use when asked to اعمل ديزاين سيستم WPF, لوّن برنامج الوندوز, or theme a WPF app from tokens."
---

# `wpf-design-system` — Tokens → WPF ResourceDictionaries

**Markup references brushes by key (`{StaticResource PrimaryBrush}`), never hex literals. Change a token, regenerate, done — WPF apps re-theme without touching a single XAML file by hand.**

This adapter consumes the same `tokens.json` as the web adapter and emits production-ready dictionaries: light semantics in `Theme.xaml`, dark overrides in `Theme.Dark.xaml` (merge dark *after* light), plus implicit control styles driven only by those resources.

## 1. When to Use / When Not

| Situation | Use this skill? |
| :--- | :--- |
| WPF (.NET) desktop app needs a token-driven theme | **Yes** — core case |
| WinUI 3 / UWP | Close cousin: dictionaries are XAML-compatible, but platform controls/styles differ — adapt keys manually |
| Web or mobile surfaces | No — `web-design-system` / `mobile-design-system` (same tokens) |

## 2. Gates

| Gate | Check |
| :--- | :--- |
| `T3` | Parity: every resolved token color exists as a brush key in the dictionaries (scale + semantic) |
| `T5` | Styles reference resources only — no hex literals inside `<Style>` setters |
| XAML validity | Both dictionaries parse as well-formed XML with a `ResourceDictionary` root |

Key naming and integration: [`references/wpf-mapping.md`](references/wpf-mapping.md).

## 3. Procedure

1. **Build tokens first** (`design-tokens`): `token_build.py --tokens brand-tokens.json --check`.
2. **Generate:**
   ```bash
   python3 skills/wpf-design-system/scripts/build_wpf.py \
     --tokens brand-tokens.json --out-dir Themes
   ```
   Outputs: `Theme.xaml`, `Theme.Dark.xaml` (when dark semantics exist), `WPF-INTEGRATION.md`.
3. **Merge in `App.xaml`** exactly as the integration guide shows (light first, dark second). For light-only apps, merge only `Theme.xaml`.
4. **Verify in Visual Studio / `dotnet build`:** implicit styles now theme every `Window`/`Button`/`TextBox`/`Label`/data-grid header. Dynamic theme switching later = swap the dark merged dictionary at runtime.
5. **Fonts:** `SansFont`/`MonoFont` use token family names — install the Arabic font packages on target machines or embed + alias, per the integration guide.

### Defaults

- Implicit styles are setter-only (no hand-written control templates in v1): Background/Foreground/FontFamily/FontSize/Padding from tokens; customize templates per-app on top of these brushes.
- Font sizes convert rem→px at 16px base (`sys:Double` resources); corner radii likewise.

## 4. Report Contract

- Output paths + brush/style counts + dark-dictionary presence
- Merge instructions quoted (App.xaml snippet) so the user can apply without opening the guide
- Font installation caveat stated explicitly

## 5. Failure Modes

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| `StaticResource` not found at runtime | Dictionary not merged, or dark merged *before* light | Follow WPF-INTEGRATION.md order exactly |
| Colors look right but fonts fall back | Token fonts not installed on the machine | Install/embed families from tokens.json (SansFont stack) |
| XAML parse error after hand-edit | Generated file was edited | Never edit Theme*.xaml — change tokens.json and regenerate |
| Styles not applying to a control | Control already has a local Style/Template | Implicit styles lose to explicit ones by WPF rules — expected; restyle locally referencing the same brushes |
