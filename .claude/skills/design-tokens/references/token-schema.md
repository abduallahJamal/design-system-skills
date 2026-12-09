# Token Schema — tokens.json Contract

Read this when authoring or debugging a tokens file.

## 1. Groups

| Group | Required | Shape |
| :--- | :--- | :--- |
| `color` | ✅ | Scale groups → shade → hex (`#RRGGBB`, `#RGB` and `#AARRGGBB` accepted) |
| `semantic` | ✅ | Alias name → hex **or** `"{color.group.shade}"` reference |
| `dark` | optional | Semantic overrides with the same rules; generates dark outputs |
| `font.family` | ✅ (inside `font`) | Name → ordered font stack (Arabic-capable first when the product is Arabic) |
| `font.size` | ✅ | Name → rem string (`base` = 1rem anchor) |
| `font.weight` | — | Name → number |
| `font.lineHeight` | — | Name → unitless string |
| `radius` | ✅ | Name → rem/px string |
| `spacing` | ✅ | Name → rem string (4px-base multiples recommended) |
| `shadow` | — | Name → CSS box-shadow string |
| `motion` | — | `{duration: {name: "150ms"}, easing: {name: "cubic-bezier(...)"}}` |
| `name` | — | Human brand name (used by adapters/styleguide) |

## 2. References & Resolution

- Any string value of the exact form `"{a.b.c}"` is a reference into the raw tree; resolution is recursive with cycle detection.
- Scales hold **hex only**; semantics hold **references** (or hex for one-offs like pure white surfaces). This keeps a rebrand to a one-line semantic remap.
- Missing reference or cycle ⇒ build fails (exit 2) naming the path. There is no silent fallback.

## 3. Naming Conventions

- Color scales by intensity: `50` (99% light) → `950` (near black). Semantic names are roles, not appearances: `primary`, `background`, `surface`, `surface-alt`, `text`, `text-muted`, `border`, `on-primary`, plus status roles `success`/`warning`/`danger`/`info`.
- Platform keys are generated from these names deterministically: CSS `--color-brand-500` / `--color-primary`, XAML `Brand500Brush` / `PrimaryBrush`, Dart `brand500` / `primary`. Never rename a semantic key casually — every adapter breaks loudly (parity gate), which is the point.

## 4. Generated Outputs (token_build.py)

| File | Consumer |
| :--- | :--- |
| `tokens.css` | Web/HTML `:root` vars + `[data-theme="dark"]` overrides |
| `tailwind.css` | Tailwind v4 `@theme` block |
| `Theme.xaml` / `Theme.Dark.xaml` | WPF merged dictionaries |
| `app_theme.dart` | Flutter `AppColors` + `AppTheme.light()/dark()` |
| `tokens.resolved.json` | Flat resolved tree for any other tooling |
| `build-report.json` | Contrast pairs + parity verdict (machine-readable gate evidence) |

## 5. Contrast Contract (T2)

Pairs checked in every defined context (light always, dark when `dark` exists):
`text` on `background`/`surface`, `text-muted` on `surface`/`background`,
`on-primary` on `primary` — all ≥ 4.5:1 (WCAG AA normal text). Adjust scale
steps/semantic mapping to pass; never exempt a pair.
