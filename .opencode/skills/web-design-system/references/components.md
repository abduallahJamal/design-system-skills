# Web Components — Inventory & Rules

## 1. What the Styleguide Demonstrates

| Block | Classes | Token dependencies |
| :--- | :--- | :--- |
| Top bar | `.topbar`, `.brand` | `--color-border`, `--font-weight-bold` |
| Buttons | `.btn`, `.btn-primary`, `.btn-secondary`, `.btn-danger`, `.btn-ghost`, `.btn-sm`, `.btn-lg`, `:disabled`, `:focus-visible` | `--color-primary/-hover`, `--color-on-primary`, `--color-danger`, `--radius-md/lg`, `--duration-fast`, `--easing-standard` |
| Forms | `.field`, `.input`, `select.input`, checkbox | `--color-surface`, `--color-border`, `--radius-md` |
| Cards & badges | `.card`, `.badge`, `.badge-success` | `--color-surface/-alt`, `--shadow-md`, `--radius-full` |
| Alerts | `.alert-success/-warning/-danger` | semantic status colors as border accents |
| Table | `table.data` | `--color-primary` header, `--color-border` row dividers |
| Swatches | `.swatch` grid | fills via `var(--color-*)`; hex shown as text labels only |
| Typography | scale demos | `--font-size-*`, `--leading-*`, weights |

## 2. Hard Rules (gates T4/T5)

- **Logical properties only** for direction-sensitive CSS: `margin-inline-*`, `padding-inline-*`, `inset-inline-*`, `border-inline-*`, `text-align: start`. Physical `left/right` in component code fails review.
- **No hex/rgb literals** in component CSS or inline styles. Shadows may use token shadows; overlays use `color-mix()` with token colors.
- **Focus must be visible:** `:focus-visible` ring uses `--color-primary` — never remove it for aesthetics.
- **Dark mode = data attribute swap** of semantic vars only; component CSS never branches on theme.

## 3. Porting to a Real App

1. Copy generated `tokens.css` (or `tailwind.css` for Tailwind v4 `@theme`) into the app.
2. Lift component CSS verbatim (or translate class-for-class into your CSS-in-JS), keeping `var(--…)` references.
3. Replace styleguide demo content with real routes — keep the styleguide itself as a living `/styleguide` page in dev builds.
