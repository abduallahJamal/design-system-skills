---
name: design-system
description: "Router for the whole design-system suite: intake (brand, platforms, Arabic, dark mode), scaffold tokens.json from a preset, then run token build + web/WPF/Flutter adapters in order and report every gate. Use when asked to اعمل ديزاين سيستم كامل, ابدأ براند جديد من الصفر, وحّد تصميم كل المنصات, or set up a design system end-to-end."
---

# `design-system` — Router: Brand In, Every Platform Themed

**One intake, one token file, every platform generated — the router never styles anything by hand. If a platform output is missing or a gate is red, the run is not done.**

This skill sequences the suite for a user who just says "I need a design system": it collects the few decisions that matter, scaffolds `tokens.json`, proves it with the token gates, then runs each requested adapter and reports the evidence.

## 1. When to Use / When Not

| Situation | Use this skill? |
| :--- | :--- |
| New product/brand needing a coherent theme across web + desktop + mobile | **Yes** — start here |
| Single platform only, tokens already exist | Skip router — run that adapter skill directly |
| Existing design system to audit only | Start with `design-tokens` validation of their token file (if any) |

## 2. Intake (ask only what's missing)

| Question | Default if unanswered | Maps to |
| :--- | :--- | :--- |
| Brand name? | Required (ask) | `--name` |
| Brand color / preset? | `teal` | `--preset teal\|navy\|plum`, optional `--primary600` hex override |
| Which platforms? | web only | adapters to run: styleguide / WPF / Flutter |
| Arabic UI needed? | Yes (stacks are Arabic-first anyway) | styleguide RTL section + font stacks |
| Dark mode? | Yes (`dark` semantics scaffolded) | `Theme.Dark.xaml`, `[data-theme=dark]`, `AppTheme.dark()` |

Full checklist: [`references/intake-checklist.md`](references/intake-checklist.md).

## 3. Procedure

1. **Scaffold tokens:**
   ```bash
   python3 skills/design-system/scripts/plan_design_system.py \
     --preset teal --name "Noor" --out brand-tokens.json
   ```
2. **Prove tokens (T1–T3):**
   ```bash
   python3 skills/design-tokens/scripts/token_build.py --tokens brand-tokens.json --check
   ```
   Red here = stop and fix tokens (remap semantics / adjust the 600 step). Never proceed to adapters on red tokens.
3. **Run requested adapters in order** — web styleguide, WPF dictionaries, Flutter theme (commands in each adapter skill). Outputs land side by side from the same token file.
4. **Open the styleguide** and eyeball light/dark + the Arabic RTL section — the human gate no script replaces.
5. **Report** using the contract below. Commit `brand-tokens.json` (the source) — generated outputs are reproducible artifacts.

## 4. Report Contract

- Intake decisions taken (preset, platforms, dark on/off) + tokens path
- Gate evidence quoted: contrast pairs summary, parity verdict, per-adapter outputs list
- Visual check confirmation (styleguide opened, dark toggled, RTL section checked) or explicit "not opened"

## 5. Failure Modes

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| Scaffolded preset fails contrast | `--primary600` override too light for white text | Darken the 600 step or drop the override; re-run `--check` |
| Adapter output missing a platform | Not selected at intake | Re-run just that adapter — tokens are already proven |
| Styleguide fonts look generic | Arabic/Latin fonts not installed locally | Expected fallback; register real fonts in the consuming app per adapter guides |
| User wants SwiftUI/Compose | Not in v1 adapters | Say so honestly; tokens.json already carries everything those adapters will need |
