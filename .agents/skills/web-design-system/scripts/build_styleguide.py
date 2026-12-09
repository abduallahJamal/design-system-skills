#!/usr/bin/env python3
"""build_styleguide: tokens.css -> single-file styleguide.html.

Embeds the generated tokens.css verbatim, then renders component demos
(buttons, forms, cards, badges, alerts, table), color swatches (labels show
hex values as text; swatch fills use var(--color-*) only), typography scale,
dark-mode toggle, and an Arabic RTL section. Component CSS uses logical
properties (margin-inline-start, inset-inline-end...) so the same classes
mirror correctly in RTL — and contains zero hardcoded hex colors (the T5
gate: token values live only in the embedded token block).

Inputs: --tokens-css <tokens.css> (from design-tokens token_build.py)
        --tokens <tokens.json>    (optional; brand name)
Output: --out styleguide.html     (self-contained, no external requests)
Exit:   0 ok, 2 bad input.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

VAR_RE = re.compile(r"--(color-[a-z0-9-]+):\s*(#[0-9a-fA-F]{3,8})\s*;")

COMPONENT_CSS = """
* { box-sizing: border-box; }
body { margin: 0; font-family: var(--font-sans); font-size: var(--font-size-base);
       line-height: var(--leading-normal); background: var(--color-background); color: var(--color-text); }
.wrap { max-width: 64rem; margin-inline: auto; padding-inline: var(--spacing-lg); padding-block: var(--spacing-xl); }
h1, h2, h3 { line-height: var(--leading-tight); }
nav.topbar { display: flex; align-items: center; justify-content: space-between; gap: var(--spacing-base);
  padding-block: var(--spacing-base); border-block-end: 1px solid var(--color-border); }
nav.topbar .brand { font-weight: var(--font-weight-bold); font-size: var(--font-size-lg); }
.btn { display: inline-flex; align-items: center; gap: var(--spacing-xs); cursor: pointer;
  font-family: inherit; font-size: var(--font-size-base); font-weight: var(--font-weight-medium);
  padding-block: var(--spacing-sm); padding-inline: var(--spacing-base);
  border-radius: var(--radius-md); border: 1px solid transparent;
  transition: background-color var(--duration-fast) var(--easing-standard); }
.btn-primary { background: var(--color-primary); color: var(--color-on-primary); }
.btn-primary:hover { background: var(--color-primary-hover); }
.btn-secondary { background: var(--color-surface-alt); color: var(--color-text); border-color: var(--color-border); }
.btn-danger { background: var(--color-danger); color: var(--color-on-primary); }
.btn-ghost { background: transparent; color: var(--color-primary); }
.btn[disabled] { opacity: .55; cursor: not-allowed; }
.btn-sm { font-size: var(--font-size-sm); padding-block: var(--spacing-xs); padding-inline: var(--spacing-sm); }
.btn-lg { font-size: var(--font-size-lg); padding-block: var(--spacing-base); padding-inline: var(--spacing-lg); border-radius: var(--radius-lg); }
.card { background: var(--color-surface); border: 1px solid var(--color-border);
  border-radius: var(--radius-lg); box-shadow: var(--shadow-md); padding: var(--spacing-lg); }
.card h3 { margin-block-start: 0; }
.badge { display: inline-block; font-size: var(--font-size-sm); font-weight: var(--font-weight-semibold);
  padding-block: var(--spacing-2xs); padding-inline: var(--spacing-sm); border-radius: var(--radius-full);
  background: var(--color-surface-alt); color: var(--color-text); }
.badge-success { background: var(--color-success); color: var(--color-on-primary); }
.alert { border-radius: var(--radius-md); padding: var(--spacing-base); margin-block-end: var(--spacing-base);
  border: 1px solid var(--color-border); background: var(--color-surface); }
.alert-success { border-color: var(--color-success); }
.alert-warning { border-color: var(--color-warning); }
.alert-danger { border-color: var(--color-danger); }
.field { display: flex; flex-direction: column; gap: var(--spacing-xs); margin-block-end: var(--spacing-base); }
.field label { font-size: var(--font-size-sm); font-weight: var(--font-weight-medium); }
.input, select.input { font-family: inherit; font-size: var(--font-size-base); color: var(--color-text);
  background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-md);
  padding-block: var(--spacing-sm); padding-inline: var(--spacing-base); width: 100%; }
.input:focus-visible, .btn:focus-visible { outline: 3px solid var(--color-primary); outline-offset: 2px; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr)); gap: var(--spacing-lg); }
table.data { width: 100%; border-collapse: collapse; background: var(--color-surface);
  border-radius: var(--radius-lg); overflow: hidden; box-shadow: var(--shadow-sm); }
table.data th { background: var(--color-primary); color: var(--color-on-primary); text-align: start;
  padding: var(--spacing-sm) var(--spacing-base); font-size: var(--font-size-sm); }
table.data td { padding: var(--spacing-sm) var(--spacing-base); border-block-start: 1px solid var(--color-border); }
.swatches { display: grid; grid-template-columns: repeat(auto-fill, minmax(8.5rem, 1fr)); gap: var(--spacing-base); }
.swatch { border: 1px solid var(--color-border); border-radius: var(--radius-md); overflow: hidden; background: var(--color-surface); }
.swatch .chip { height: 3rem; }
.swatch .meta { padding: var(--spacing-xs) var(--spacing-sm); font-size: var(--font-size-xs); }
.swatch .meta code { font-family: var(--font-mono); }
section { margin-block-start: var(--spacing-2xl); }
.row { display: flex; flex-wrap: wrap; gap: var(--spacing-sm); align-items: center; }
.muted { color: var(--color-text-muted); }
code { font-family: var(--font-mono); }
"""


def parse_color_vars(css_text: str) -> dict[str, str]:
    return {m.group(1): m.group(2).upper() for m in VAR_RE.finditer(css_text)}


def group_of(var_name: str) -> str:
    parts = var_name.split("-")[1:]  # drop leading 'color'
    if parts and parts[-1].isdigit():
        return "-".join(parts[:-1]) or "scale"
    return "semantic"


def swatch_sections(color_vars: dict[str, str]) -> str:
    groups: dict[str, list[tuple[str, str]]] = {}
    for name in sorted(color_vars):
        groups.setdefault(group_of(name), []).append((name, color_vars[name]))
    out: list[str] = []
    for group in sorted(groups):
        out.append(f'<h3>{html.escape(group)}</h3><div class="swatches">')
        for name, hex_value in groups[group]:
            out.append(
                f'<div class="swatch"><div class="chip" style="background:var(--{name})"></div>'
                f'<div class="meta"><code>--{name}</code><br>{html.escape(hex_value)}</div></div>'
            )
        out.append("</div>")
    return "\n".join(out)


def build(tokens_css: str, brand_name: str) -> str:
    colors = parse_color_vars(tokens_css)
    esc = html.escape
    parts = [
        "<!DOCTYPE html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{esc(brand_name)} — Design System Styleguide</title>",
        "<style>",
        tokens_css.strip(),
        COMPONENT_CSS,
        "</style>",
        "</head>",
        "<body>",
        '<div class="wrap">',
        '<nav class="topbar">',
        f'<span class="brand">{esc(brand_name)}</span>',
        '<button class="btn btn-secondary btn-sm" id="theme-toggle" type="button">Dark / ليلي</button>',
        "</nav>",
        "<h1>Design System Styleguide</h1>",
        '<p class="muted">Generated from tokens.css — every value below comes from a design token. '
        "Toggle dark mode, then scroll to the Arabic RTL section.</p>",
        "<section><h2>Buttons / الأزرار</h2><div class=\"row\">"
        '<button class="btn btn-primary">Primary</button>'
        '<button class="btn btn-secondary">Secondary</button>'
        '<button class="btn btn-danger">Danger</button>'
        '<button class="btn btn-ghost">Ghost</button>'
        '<button class="btn btn-primary" disabled>Disabled</button>'
        '<button class="btn btn-primary btn-sm">Small</button>'
        '<button class="btn btn-primary btn-lg">Large</button>'
        "</div></section>",
        "<section><h2>Forms</h2>"
        '<div class="field"><label for="f-name">Full name</label>'
        '<input class="input" id="f-name" placeholder="Jane Smith"></div>'
        '<div class="field"><label for="f-plan">Plan</label>'
        '<select class="input" id="f-plan"><option>Starter</option><option>Pro</option></select></div>'
        '<label><input type="checkbox" checked> Email me product news</label>'
        "</section>",
        "<section><h2>Cards, badges & alerts</h2><div class=\"grid\">"
        '<div class="card"><h3>Card title</h3><p class="muted">Surface card on the page background token.</p>'
        '<span class="badge">Neutral</span> <span class="badge badge-success">Active</span></div>'
        '<div><div class="alert alert-success">Saved successfully.</div>'
        '<div class="alert alert-warning">Storage almost full.</div>'
        '<div class="alert alert-danger">Payment failed.</div></div>'
        "</div></section>",
        "<section><h2>Table</h2><table class=\"data\"><thead><tr><th>Item</th><th>Qty</th><th>Total</th></tr></thead>"
        "<tbody><tr><td>Workstation</td><td>10</td><td>850,000</td></tr>"
        "<tr><td>Installation</td><td>1</td><td>50,000</td></tr></tbody></table></section>",
        "<section><h2>Typography scale</h2>"
        '<p style="font-size:var(--font-size-3xl);font-weight:var(--font-weight-bold);line-height:var(--leading-tight)">3xl — Heading</p>'
        '<p style="font-size:var(--font-size-xl)">xl — Section heading</p>'
        '<p style="font-size:var(--font-size-base)">base — Body text used for paragraphs and controls.</p>'
        '<p style="font-size:var(--font-size-sm)" class="muted">sm — Supporting text</p>'
        '<p style="font-size:var(--font-size-xs)" class="muted">xs — Caption</p></section>',
        "<section><h2>Colors / الألوان</h2>",
        swatch_sections(colors),
        "</section>",
        '<section dir="rtl" lang="ar"><h2>قسم عربي RTL</h2>'
        '<div class="card"><h3>فاتورة رقم 148</h3>'
        '<p>إجمالي المستحق <strong>850,000 جنيه</strong> — الدفع خلال عشرة أيام من تاريخ الإصدار.</p>'
        '<div class="row"><button class="btn btn-primary">ادفع الآن</button>'
        '<button class="btn btn-secondary">تنزيل PDF</button></div></div></section>',
        "</div>",
        "<script>",
        "document.getElementById('theme-toggle').addEventListener('click', function () {",
        "  var el = document.documentElement;",
        "  el.dataset.theme = el.dataset.theme === 'dark' ? '' : 'dark';",
        "});",
        "</script>",
        "</body>",
        "</html>",
        "",
    ]
    return "\n".join(parts)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="tokens.css -> self-contained styleguide.html")
    parser.add_argument("--tokens-css", required=True, help="Generated tokens.css (design-tokens skill)")
    parser.add_argument("--tokens", default=None, help="tokens.json (optional; brand name)")
    parser.add_argument("--out", required=True, help="styleguide.html output path")
    args = parser.parse_args(argv)

    css_path = Path(args.tokens_css)
    if not css_path.is_file():
        print(f"error: tokens.css not found: {css_path} (run design-tokens token_build.py first)", file=sys.stderr)
        return 2
    brand = "Design System"
    if args.tokens:
        tokens_path = Path(args.tokens)
        if tokens_path.is_file():
            try:
                brand = json.loads(tokens_path.read_text(encoding="utf-8")).get("name", brand) or brand
            except (json.JSONDecodeError, UnicodeDecodeError):
                pass
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(css_path.read_text(encoding="utf-8"), brand), encoding="utf-8")
    print(f"styleguide: wrote {out} ({out.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
