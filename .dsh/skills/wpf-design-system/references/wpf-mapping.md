# WPF Mapping — Token Keys to ResourceDictionary Entries

## 1. Naming (deterministic, shared with token_build.py previews)

| Token | XAML key |
| :--- | :--- |
| `color.brand.500` | `Brand500Brush` (SolidColorBrush) |
| `semantic.primary` | `PrimaryBrush` |
| `semantic.on-primary` | `OnPrimaryBrush` |
| `semantic.text-muted` | `TextMutedBrush` |
| `font.family.sans` | `SansFont` (FontFamily) |
| `font.size.base` | `FontSizeBase` (sys:Double, rem×16) |
| `radius.md` | `RadiusMd` (CornerRadius, rem×16) |

Dark semantics live in `Theme.Dark.xaml` under the *same* semantic keys — merge it after `Theme.xaml` and brushes resolve to dark values with zero markup changes.

## 2. Implicit Styles Shipped

`Window` (Background, FontFamily, FontSize) · `Button` (Primary/OnPrimary, padding from spacing tokens) · `TextBox` (Surface/Text/Border brushes) · `Label` (Text brush) · `DataGridColumnHeader` (Primary header, SemiBold). All setter values are `StaticResource` references — T5 holds by construction.

## 3. Integration Checklist

1. Copy `Theme.xaml` (+ `Theme.Dark.xaml`) into the app (e.g. `Themes/` folder, build action Resource/Page as appropriate).
2. Merge in `App.xaml` per `WPF-INTEGRATION.md`.
3. Install/embed token fonts; verify Arabic text renders with the Arabic family first in stack.
4. `dotnet build` — XAML compiler is the final well-formedness check beyond our XML parse.
