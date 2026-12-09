---
name: design-tokens
description: "Single source of truth for design values: author a tokens.json (colors, semantic aliases, typography incl. Arabic fonts, spacing, radius, shadows, motion, dark semantics), validate schema + WCAG contrast, and generate CSS/Tailwind/WPF-XAML/Flutter-Dart outputs with cross-platform parity enforced. Use when asked to اعمل ديزاين سيستم, ابنِ توكنز التصميم, وحّد ألوان وخطوط المشروع, or build a design-token pipeline. "
---

# `design-tokens` — One Truth, Every Platform

**Never hardcode a color, size, or radius outside tokens.json: if a value isn't in the token file, it doesn't go in generated CSS, XAML, or Dart. Change the token once; every platform regenerates.**

This is the engine room of the suite. The other skills (web, WPF, mobile) are adapters; this skill owns the schema, the build, the contrast gate, and the parity proof that all platforms still describe the same design.

## 1. When to Use / When Not

| Situation | Use this skill? |
| :--- | :--- |
| New product/brand needing a design system across platforms | **Yes** — start here, then run the platform adapters |
| One-off page/app styling with no reuse | No — direct CSS/XAML is cheaper; tokens pay off from the second surface |
| Auditing an existing codebase's colors/fonts | Partially — extract values into tokens.json first (manual/agent step), then this build proves consistency |

## 2. Gates (T1–T3 + T5-partial)

| Gate | Check | Engine |
| :--- | :--- | :--- |
| `T1` | Schema + reference integrity: required groups present, every `{path}` reference resolves, no cycles, every color is hex | `token_build.py` validation |
| `T2` | WCAG contrast: semantic text pairs ≥ 4.5:1 in light **and** dark contexts | `token_build.py` contrast report |
| `T3` | Cross-platform parity: every resolved color appears in CSS, XAML and Dart outputs | `token_build.py` parity check |
| `T5` | No hardcoded values downstream: adapters consume generated files/vars only (enforced per-adapter; see web skill T5 strip-check) | Suite validate |

Schema, reference syntax, naming conventions: [`references/token-schema.md`](references/token-schema.md).

## 3. Procedure

1. **Author `tokens.json`** (start from `examples/brand-tokens.json` in the suite root and adapt): color scales → semantic aliases (`primary`, `background`, `text`…) as `{color.brand.600}` references → optional `dark` semantic overrides. Never put the same hex in two scale slots by copy-paste drift — reference it.
2. **Validate + preview gates:**
   ```bash
   python3 skills/design-tokens/scripts/token_build.py --tokens brand-tokens.json --check
   ```
   Fix contrast failures by adjusting the *semantic* mapping or the scale step — never by exempting a pair.
3. **Generate all platform outputs:**
   ```bash
   python3 skills/design-tokens/scripts/token_build.py --tokens brand-tokens.json --out-dir design-tokens-out
   ```
   Outputs: `tokens.css`, `tailwind.css`, `Theme.xaml`, `Theme.Dark.xaml` (when dark defined), `app_theme.dart`, `tokens.resolved.json`, `build-report.json`. Commit the tokens JSON + resolved JSON; generated files should be regenerated, not hand-edited.
4. **Hand off** to adapters: web (`web-design-system`), WPF (`wpf-design-system`), Flutter (`mobile-design-system`) consume these outputs. The `design-system` router sequences the whole flow.

### Defaults in the example brand

- Scales: brand (teal) 50–900, neutral 50–950, success/warning/danger/info 500/600
- Typography: Arabic-first sans stack (IBM Plex Sans Arabic → IBM Plex Sans → Segoe UI), 8-step size scale in rem, 4 weights
- Spacing on a 4px base (0.125rem steps), radius sm→full, 3 shadows, motion fast/normal/slow

## 4. Report Contract

- Token file path + resolved color count + contrast table (context, pair, ratio, required) quoted back
- Parity verdict + output file list with sizes
- Any semantic pair you changed to pass T2, and why

## 5. Failure Modes

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| `unresolved token reference` | Typo in `{path}` or missing scale step | Fix the reference in tokens.json; refs are exact paths (`color.brand.600`) |
| `cyclic token reference` | A aliases B aliases A | Break the cycle: aliases point at scales, scales hold hex only |
| Contrast FAIL (e.g. text-muted) | Muted step too light for its surface | Darken the muted step or remap semantic to a deeper step; re-run `--check` |
| Parity FAIL | A generator dropped a color (new group/shape) | Fix the generator in `token_build.py`; never hand-patch outputs |
| Dart/XAML compile errors downstream | Generated code assumes registering fonts (Dart) — see mobile skill | Follow adapter README notes; token values themselves are format-verified here |
