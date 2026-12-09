# Intake Checklist — Router Questions & Flag Mapping

Ask only what's missing; defaults exist for every row except brand name.

| # | Question (EN / عربي) | Options | Default | Flag / effect |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Brand/product name? / اسم البراند أو المنتج؟ | free text | — (required) | `--name` |
| 2 | Brand color direction? / لون البراند الرئيسي؟ | teal · navy · plum · custom hex | `teal` | `--preset`, `--primary600` |
| 3 | Which platforms? / أي منصات؟ | web / WPF / Flutter (multi) | web | adapters to run in step 3 |
| 4 | Arabic UI? / فيه واجهات عربية؟ | yes / no | yes | font stacks are Arabic-first either way; RTL section in styleguide |
| 5 | Dark mode? / وضع ليلي؟ | yes / no | yes | `dark` semantics scaffolded when yes |

## Presets (plan_design_system.py)

| Preset | 500 | 600 (primary) | Character |
| :--- | :--- | :--- | :--- |
| `teal` | `#279e88` | `#1b7a67` | Calm teal-green (default; proven contrast) |
| `navy` | `#3b82f6` | `#2563eb` | Trust blue |
| `plum` | `#a855f7` | `#9333ea` | Vivid purple |

All presets share neutrals, status colors, typography (Arabic-first), spacing/radius/shadow/motion scales — only the brand scale changes. `--primary600` overrides the 600 step only; the contrast gate (T2) judges the result before any adapter runs.

## After intake

Sequence is fixed: scaffold → `token_build --check` → adapters → open styleguide → report. Never reorder proof after generation.
