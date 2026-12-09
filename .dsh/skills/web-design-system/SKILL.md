---
name: web-design-system
description: "Apply design tokens to websites and standalone HTML: generate a self-contained styleguide page (colors, type, buttons, forms, cards, alerts, tables) from tokens.css with dark-mode toggle and an Arabic RTL section, using logical CSS properties only. Use when asked to اعمل ديزاين سيستم لموقع, ولّد صفحة ستايل جايد, or apply tokens to HTML/web UI."
---

# `web-design-system` — Tokens → Living Styleguide & Components

**Component CSS consumes `var(--color-*)` and logical properties only: if a hex value or a physical `left/right` margin appears in component code, the gate fails. The styleguide is the proof — open it and every token is visible.**

This adapter turns the `design-tokens` outputs into a browser-viewable design system: one self-contained HTML page (no external requests) demonstrating every token and core component, in LTR and Arabic RTL, light and dark.

## 1. When to Use / When Not

| Situation | Use this skill? |
| :--- | :--- |
| New website/HTML project needs a themed component base | **Yes** — generate styleguide, lift components into the app |
| Existing site restyle | Yes — regenerate tokens, diff the styleguide, port components block by block |
| WPF or Flutter surfaces | No — use `wpf-design-system` / `mobile-design-system` (same tokens) |

## 2. Gates

| Gate | Check |
| :--- | :--- |
| `T3` (from tokens) | tokens.css inputs already passed parity + contrast in `design-tokens` |
| `T4` | RTL correctness: component CSS uses logical properties (`margin-inline-*`, `padding-inline-*`, `inset-inline-*`, `text-align: start`); Arabic section renders mirrored |
| `T5` | No hardcoded hex in component CSS or inline styles — hexes exist only inside the embedded token block and as swatch *labels* (text, not styling) |

Component inventory and rules: [`references/components.md`](references/components.md).

## 3. Procedure

1. **Build tokens first** (design-tokens skill): `token_build.py --tokens brand-tokens.json --out-dir design-tokens-out`.
2. **Generate the styleguide:**
   ```bash
   python3 skills/web-design-system/scripts/build_styleguide.py \
     --tokens-css design-tokens-out/tokens.css \
     --tokens brand-tokens.json --out styleguide.html
   ```
3. **Open `styleguide.html` in a browser.** Verify: swatches match brand colors, buttons/cards/table render, dark toggle flips `[data-theme="dark"]` semantics, Arabic section mirrors (nav/buttons flip sides correctly).
4. **Port to the real app:** copy `tokens.css` into the project, then lift component classes from the generated page into your CSS framework of choice (plain CSS, Tailwind via `tailwind.css` `@theme`, or CSS modules) — keep `var(--…)` references intact.

### Defaults

- Dark mode = `[data-theme="dark"]` attribute (toggle in the styleguide); respect `prefers-color-scheme` in production code on top of the same tokens
- Fonts come from the token stack only — the styleguide loads no external fonts; register real font files in the consuming app
- No JavaScript framework assumptions: the page is vanilla HTML/CSS + a 4-line theme toggle

## 4. Report Contract

- Styleguide path + byte size, token source paths used
- T4/T5 check results (logical-properties audit, hex scan outside token block)
- Which components were lifted into the target app vs. left in the styleguide only

## 5. Failure Modes

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| Colors all default/black | tokens.css not embedded or stale | Regenerate tokens, rebuild styleguide — never patch hexes into components |
| Dark toggle does nothing | `dark` semantics missing in tokens.json | Add `dark` group (design-tokens schema) and rebuild |
| RTL section not mirrored | Physical properties crept into custom CSS | Replace `margin-left/right`, `text-align:left` etc. with logical equivalents |
| Fonts fall back to generic | Arabic font not installed/loaded in host app | Register the token font stack in the consuming app (this generator loads nothing external by design) |
