#!/usr/bin/env python3
"""plan_design_system: scaffold a brand tokens.json from a preset.

Writes a complete tokens.json (color scales, semantics with references,
Arabic-first typography, spacing/radius/shadow/motion, dark semantics)
ready for design-tokens/token_build.py validation and every adapter.

Usage:
  python3 plan_design_system.py --preset teal --name "Noor" --out tokens.json
  python3 plan_design_system.py --preset navy --name "Delta" --out tokens.json --primary600 "#1d4ed8"

Exit: 0 ok, 2 bad input. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PRESETS: dict[str, dict[str, str]] = {
    "teal": {
        "50": "#effaf8", "100": "#d8f3ec", "200": "#b2e6d9", "300": "#82d3c0",
        "400": "#4cb8a3", "500": "#279e88", "600": "#1b7a67", "700": "#176355",
        "800": "#145046", "900": "#114239",
    },
    "navy": {
        "50": "#eff6ff", "100": "#dbeafe", "200": "#bfdbfe", "300": "#93c5fd",
        "400": "#60a5fa", "500": "#3b82f6", "600": "#2563eb", "700": "#1d4ed8",
        "800": "#1e40af", "900": "#1e3a8a",
    },
    "plum": {
        "50": "#faf5ff", "100": "#f3e8ff", "200": "#e9d5ff", "300": "#d8b4fe",
        "400": "#c084fc", "500": "#a855f7", "600": "#9333ea", "700": "#7e22ce",
        "800": "#6b21a8", "900": "#581c87",
    },
}

NEUTRAL = {
    "50": "#f8fafc", "100": "#f1f5f9", "200": "#e2e8f0", "300": "#cbd5e1",
    "400": "#94a3b8", "500": "#64748b", "600": "#475569", "700": "#334155",
    "800": "#1e293b", "900": "#0f172a", "950": "#020617",
}

HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def build_tokens(preset: str, name: str, primary600: str | None) -> dict:
    brand = dict(PRESETS[preset])
    if primary600:
        brand["600"] = primary600
    return {
        "name": name,
        "color": {
            "brand": brand,
            "neutral": dict(NEUTRAL),
            "success": {"500": "#16a34a", "600": "#15803d"},
            "warning": {"500": "#d97706", "600": "#b45309"},
            "danger": {"500": "#dc2626", "600": "#b91c1c"},
            "info": {"500": "#2563eb", "600": "#1d4ed8"},
        },
        "semantic": {
            "primary": "{color.brand.600}",
            "primary-hover": "{color.brand.700}",
            "on-primary": "#ffffff",
            "background": "{color.neutral.50}",
            "surface": "#ffffff",
            "surface-alt": "{color.neutral.100}",
            "text": "{color.neutral.900}",
            "text-muted": "{color.neutral.600}",
            "border": "{color.neutral.200}",
            "success": "{color.success.600}",
            "warning": "{color.warning.600}",
            "danger": "{color.danger.600}",
            "info": "{color.info.600}",
        },
        "dark": {
            "primary": "{color.brand.400}",
            "primary-hover": "{color.brand.300}",
            "on-primary": "{color.neutral.950}",
            "background": "{color.neutral.950}",
            "surface": "{color.neutral.900}",
            "surface-alt": "{color.neutral.800}",
            "text": "{color.neutral.50}",
            "text-muted": "{color.neutral.400}",
            "border": "{color.neutral.700}",
        },
        "font": {
            "family": {
                "sans": ["IBM Plex Sans Arabic", "IBM Plex Sans", "Segoe UI", "sans-serif"],
                "mono": ["IBM Plex Mono", "Consolas", "monospace"],
            },
            "size": {
                "xs": "0.75rem", "sm": "0.875rem", "base": "1rem", "lg": "1.125rem",
                "xl": "1.25rem", "2xl": "1.5rem", "3xl": "1.875rem", "4xl": "2.25rem",
            },
            "weight": {"regular": 400, "medium": 500, "semibold": 600, "bold": 700},
            "lineHeight": {"tight": "1.25", "normal": "1.5", "relaxed": "1.75"},
        },
        "radius": {"sm": "0.375rem", "md": "0.5rem", "lg": "0.75rem", "xl": "1rem", "full": "9999px"},
        "spacing": {
            "2xs": "0.125rem", "xs": "0.25rem", "sm": "0.5rem", "md": "0.75rem",
            "base": "1rem", "lg": "1.5rem", "xl": "2rem", "2xl": "3rem", "3xl": "4rem",
        },
        "shadow": {
            "sm": "0 1px 2px rgba(2, 6, 23, 0.06)",
            "md": "0 4px 12px rgba(2, 6, 23, 0.10)",
            "lg": "0 12px 32px rgba(2, 6, 23, 0.14)",
        },
        "motion": {
            "duration": {"fast": "150ms", "normal": "250ms", "slow": "400ms"},
            "easing": {"standard": "cubic-bezier(0.2, 0, 0, 1)"},
        },
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Scaffold tokens.json from a brand preset.")
    parser.add_argument("--preset", choices=sorted(PRESETS), default="teal")
    parser.add_argument("--name", required=True, help="Brand/product name (cover + styleguide title)")
    parser.add_argument("--primary600", default=None,
                        help="Override brand 600 hex (e.g. '#1d4ed8'); contrast gate will judge it")
    parser.add_argument("--out", required=True, help="tokens.json output path")
    args = parser.parse_args(argv)

    if args.primary600 and not HEX_RE.match(args.primary600):
        print(f"error: --primary600 must be hex like #1d4ed8, got {args.primary600!r}", file=sys.stderr)
        return 2

    tokens = build_tokens(args.preset, args.name, args.primary600)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(tokens, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"plan: scaffolded '{args.name}' (preset={args.preset}) -> {out}")
    print("next: token_build.py --tokens <file> --check, then run the platform adapters you need "
          "(build_styleguide.py / build_wpf.py / build_flutter.py)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
