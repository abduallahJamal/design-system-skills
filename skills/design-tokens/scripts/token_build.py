#!/usr/bin/env python3
"""token_build: design tokens -> CSS / Tailwind / WPF XAML / Flutter Dart.

Single source of truth in: one tokens JSON (colors, semantic aliases with
"{path}" references, typography, spacing, radius, shadows, motion, optional
dark semantics). Outputs (deterministic, stdlib only):
  tokens.css        :root custom properties + [data-theme="dark"] overrides
  tailwind.css      Tailwind v4 @theme block (colors/fonts/text/radius/shadow)
  Theme.xaml        WPF ResourceDictionary (light semantics)
  Theme.Dark.xaml   WPF ResourceDictionary (dark semantics, when defined)
  app_theme.dart    Flutter AppColors + AppTheme.light()/dark()
  tokens.resolved.json  fully-resolved token tree (no references left)
  build-report.json contrast results + cross-platform parity verdict

Gates: schema/reference validity, WCAG contrast (semantic pairs), and
cross-platform parity (every resolved color appears in CSS, XAML and Dart).
Exit codes: 0 = all gates pass, 1 = contrast/parity failure, 2 = bad input.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

REF_RE = re.compile(r"^\{([A-Za-z0-9_.]+)\}$")
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
REQUIRED_GROUPS = ("color", "semantic", "font", "radius", "spacing")


class TokenError(Exception):
    pass


# ---------------------------------------------------------------------------
# Resolution + validation
# ---------------------------------------------------------------------------

def resolve_tokens(raw: dict) -> dict:
    cache: dict[str, object] = {}

    def lookup(path: str, stack: tuple[str, ...]):
        if path in stack:
            raise TokenError(f"cyclic token reference: {' -> '.join(stack + (path,))}")
        if path in cache:
            return cache[path]
        node: object = raw
        for part in path.split("."):
            if not isinstance(node, dict) or part not in node:
                raise TokenError(f"unresolved token reference: {{{path}}}")
            node = node[part]
        resolved = resolve_value(node, stack + (path,))
        cache[path] = resolved
        return resolved

    def resolve_value(value, stack: tuple[str, ...] = ()):
        if isinstance(value, dict):
            return {k: resolve_value(v, stack) for k, v in value.items()}
        if isinstance(value, list):
            return [resolve_value(v, stack) for v in value]
        if isinstance(value, str):
            m = REF_RE.match(value.strip())
            if m:
                return lookup(m.group(1), stack)
        return value

    return resolve_value(raw)


def flatten_colors(resolved: dict) -> dict[str, str]:
    """{group.shade: #hex} for the color group + semantic aliases."""
    out: dict[str, str] = {}
    for group, shades in (resolved.get("color") or {}).items():
        if isinstance(shades, dict):
            for shade, value in shades.items():
                if isinstance(value, str):
                    out[f"color.{group}.{shade}"] = value
    for name, value in (resolved.get("semantic") or {}).items():
        if isinstance(value, str):
            out[f"semantic.{name}"] = value
    return out


def validate(resolved: dict) -> list[str]:
    problems: list[str] = []
    for group in REQUIRED_GROUPS:
        if not isinstance(resolved.get(group), dict) or not resolved[group]:
            problems.append(f"missing or empty token group: {group}")
    for key, value in flatten_colors(resolved).items():
        if not HEX_RE.match(value):
            problems.append(f"{key} is not a hex color: {value!r}")
    for key, value in ((resolved.get("dark") or {}).items()):
        if isinstance(value, str) and not HEX_RE.match(value):
            problems.append(f"dark.{key} is not a hex color: {value!r}")
    return problems


# ---------------------------------------------------------------------------
# WCAG contrast
# ---------------------------------------------------------------------------

def hex_rgb(value: str) -> tuple[float, float, float]:
    h = value.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) == 8:  # alpha first (#AARRGGBB in XAML convention)
        h = h[2:]
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def luminance(rgb: tuple[float, float, float]) -> float:
    def channel(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = luminance(hex_rgb(fg)), luminance(hex_rgb(bg))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


CONTRAST_PAIRS = [
    ("text", "background", 4.5),
    ("text", "surface", 4.5),
    ("text-muted", "surface", 4.5),
    ("text-muted", "background", 4.5),
    ("on-primary", "primary", 4.5),
]


def contrast_report(resolved: dict) -> list[dict]:
    report: list[dict] = []
    contexts = [("light", resolved.get("semantic") or {})]
    if isinstance(resolved.get("dark"), dict) and resolved["dark"]:
        contexts.append(("dark", resolved["dark"]))
    for ctx, sem in contexts:
        for fg_name, bg_name, required in CONTRAST_PAIRS:
            fg, bg = sem.get(fg_name), sem.get(bg_name)
            if not (isinstance(fg, str) and isinstance(bg, str)):
                continue
            if not (HEX_RE.match(fg) and HEX_RE.match(bg)):
                continue
            ratio = contrast_ratio(fg, bg)
            report.append({
                "context": ctx, "pair": f"{fg_name} on {bg_name}",
                "ratio": round(ratio, 2), "required": required,
                "pass": ratio >= required,
            })
    return report


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------

def _css_var_name(path: str) -> str:
    return "--" + path.replace(".", "-").replace("_", "-").lower()


def css_variables(resolved: dict) -> dict[str, str]:
    vars_: dict[str, str] = {}
    for path, value in flatten_colors(resolved).items():
        base = path.split(".", 1)[1] if path.startswith("color.") else path.split(".", 1)[1]
        group = path.split(".")[1] if path.startswith("color.") else "semantic"
        if path.startswith("color."):
            vars_[f"--color-{group}-{path.split('.')[2]}"] = value
        else:
            vars_[f"--color-{base}"] = value
    font = resolved.get("font") or {}
    for name, families in (font.get("family") or {}).items():
        joined = ", ".join(f'"{f}"' if (" " in f and not f.startswith('"')) else f for f in families)
        vars_[f"--font-{name}"] = joined
    for name, value in (font.get("size") or {}).items():
        vars_[f"--font-size-{name}"] = str(value)
    for name, value in (font.get("weight") or {}).items():
        vars_[f"--font-weight-{name}"] = str(value)
    for name, value in (font.get("lineHeight") or {}).items():
        vars_[f"--leading-{name}"] = str(value)
    for name, value in (resolved.get("radius") or {}).items():
        vars_[f"--radius-{name}"] = str(value)
    for name, value in (resolved.get("spacing") or {}).items():
        vars_[f"--spacing-{name}"] = str(value)
    for name, value in (resolved.get("shadow") or {}).items():
        vars_[f"--shadow-{name}"] = str(value)
    motion = resolved.get("motion") or {}
    for name, value in (motion.get("duration") or {}).items():
        vars_[f"--duration-{name}"] = str(value)
    for name, value in (motion.get("easing") or {}).items():
        vars_[f"--easing-{name}"] = str(value)
    return vars_


def render_css(resolved: dict) -> str:
    vars_ = css_variables(resolved)
    lines = ["/* Generated by token_build.py — do not edit by hand. Edit tokens JSON. */",
             ":root {"]
    lines += [f"  {k}: {v};" for k, v in sorted(vars_.items())]
    lines.append("}")
    dark = resolved.get("dark") or {}
    if dark:
        lines += ["", '[data-theme="dark"] {']
        for name, value in sorted(dark.items()):
            if isinstance(value, str):
                lines.append(f"  --color-{name}: {value};")
        lines.append("}")
    return "\n".join(lines) + "\n"


def render_tailwind(resolved: dict) -> str:
    vars_ = css_variables(resolved)
    keep = tuple(p for p in ("--color-", "--font-", "--text-", "--radius-", "--shadow-")
    )
    lines = ["/* Generated by token_build.py — Tailwind v4 @theme. */", "@theme {"]
    for k, v in sorted(vars_.items()):
        if k.startswith(keep) or k.startswith("--font-size-"):
            key = k.replace("--font-size-", "--text-", 1)
            lines.append(f"  {key}: {v};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def _pascal(name: str) -> str:
    parts = re.split(r"[^A-Za-z0-9]+", name)
    return "".join(p[:1].upper() + p[1:] for p in parts if p) or "Root"


def _rem_to_px(value) -> str:
    m = re.match(r"^([\d.]+)rem$", str(value).strip())
    return str(int(float(m.group(1)) * 16)) if m else str(value)


def render_xaml(resolved: dict, dark: bool = False) -> str:
    lines = [
        "<!-- Generated by token_build.py — do not edit by hand. Edit tokens JSON. -->",
        '<ResourceDictionary xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"',
        '                    xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"',
        '                    xmlns:sys="clr-namespace:System;assembly=mscorlib">',
    ]
    colors = flatten_colors(resolved)
    sem_src = (resolved.get("dark") if dark else resolved.get("semantic")) or resolved.get("semantic") or {}
    for path, value in sorted(colors.items()):
        if path.startswith("color."):
            key = _pascal(path.split(".")[1]) + _pascal(path.split(".")[2]) + "Brush"
            lines.append(f'  <SolidColorBrush x:Key="{key}" Color="{value.upper()}"/>')
    for name, value in sorted(sem_src.items()):
        if isinstance(value, str) and HEX_RE.match(value):
            lines.append(f'  <SolidColorBrush x:Key="{_pascal(name)}Brush" Color="{value.upper()}"/>')
    font = resolved.get("font") or {}
    for name, families in (font.get("family") or {}).items():
        joined = ", ".join(families)
        lines.append(f'  <FontFamily x:Key="{_pascal(name)}Font">{joined}</FontFamily>')
    for name, value in (font.get("size") or {}).items():
        lines.append(f'  <sys:Double x:Key="FontSize{_pascal(name)}">{_rem_to_px(value)}</sys:Double>')
    for name, value in (resolved.get("radius") or {}).items():
        lines.append(f'  <CornerRadius x:Key="Radius{_pascal(name)}">{_rem_to_px(value)}</CornerRadius>')
    lines.append("</ResourceDictionary>")
    return "\n".join(lines) + "\n"


def _dart_color(value: str) -> str:
    h = value.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) == 6:
        h = "FF" + h
    return f"0x{h.upper()}"


def _camel(name: str) -> str:
    parts = [p for p in re.split(r"[^A-Za-z0-9]+", name) if p]
    if not parts:
        return "root"
    return parts[0].lower() + "".join(p[:1].upper() + p[1:] for p in parts[1:])


def render_dart(resolved: dict) -> str:
    colors = flatten_colors(resolved)
    lines = [
        "// Generated by token_build.py — do not edit by hand. Edit tokens JSON.",
        "import 'package:flutter/material.dart';",
        "",
        "/// Design-token colors. Register the font families from tokens.json",
        "/// as assets in pubspec.yaml, then reference AppTheme.light()/dark().",
        "class AppColors {",
    ]
    for path, value in sorted(colors.items()):
        if path.startswith("color."):
            cname = _camel(path.split(".")[1]) + _pascal(path.split(".")[2])
        else:
            cname = _camel(path.split(".", 1)[1])
        lines.append(f"  static const Color {cname} = Color({_dart_color(value)});")
    dark = resolved.get("dark") or {}
    for name, value in sorted(dark.items()):
        if isinstance(value, str) and HEX_RE.match(value):
            lines.append(f"  static const Color {_camel(name)}Dark = Color({_dart_color(value)});")
    lines += ["}", "", "class AppTheme {"]
    sans = ((resolved.get("font") or {}).get("family") or {}).get("sans") or []
    font_family = sans[0] if sans else "sans-serif"
    sizes = (resolved.get("font") or {}).get("size") or {}
    heights = (resolved.get("font") or {}).get("lineHeight") or {}

    def px(key: str, default: float) -> float:
        raw = str(sizes.get(key, "")).replace("rem", "")
        try:
            return float(raw) * 16
        except ValueError:
            return default

    def lh(key: str, default: float) -> float:
        try:
            return float(str(heights.get(key, default)))
        except ValueError:
            return default

    for mode, sem_prefix, brightness in (("light", "", "Brightness.light"), ("dark", "Dark", "Brightness.dark")):
        sem = sem_prefix
        lines += [
            f"  static ThemeData {mode}() {{",
            "    return ThemeData(",
            "      useMaterial3: true,",
            f"      fontFamily: '{font_family}',",
            "      colorScheme: ColorScheme(",
            f"        brightness: {brightness},",
            f"        primary: AppColors.primary{sem},",
            f"        onPrimary: AppColors.onPrimary{sem},",
            f"        surface: AppColors.surface{sem},",
            f"        onSurface: AppColors.text{sem},",
            "      ),",
            "      textTheme: TextTheme(",
            f"        bodyLarge: TextStyle(fontSize: {px('lg', 18)}, height: {lh('normal', 1.5)}),",
            f"        bodyMedium: TextStyle(fontSize: {px('base', 16)}, height: {lh('normal', 1.5)}),",
            f"        labelLarge: TextStyle(fontSize: {px('sm', 14)}, height: {lh('tight', 1.25)}),",
            "      ),",
            "    );",
            "  }",
        ]
    if not dark:
        lines += ["", "  // No dark semantics in tokens.json — dark() mirrors light()."]
        # dark() body references *Dark consts that may not exist; alias to light values
        lines = [ln.replace("AppColors.primaryDark", "AppColors.primary")
                   .replace("AppColors.onPrimaryDark", "AppColors.onPrimary")
                   .replace("AppColors.surfaceDark", "AppColors.surface")
                   .replace("AppColors.textDark", "AppColors.text")
                 for ln in lines]
    lines.append("}")
    return "\n".join(lines) + "\n"


def parity_check(resolved: dict, css: str, xaml: str, dart: str) -> bool:
    """Every resolved hex color must appear (case-insensitive) in all 3 outputs."""
    css_u, xaml_u, dart_u = css.upper(), xaml.upper(), dart.upper()
    for value in set(flatten_colors(resolved).values()):
        hex6 = value.lstrip("#")
        if len(hex6) == 3:
            hex6 = "".join(c * 2 for c in hex6)
        if len(hex6) == 8:
            hex6 = hex6[2:]
        needle = f"#{hex6.upper()}"
        dart_needle = f"0xFF{hex6.upper()}".upper()
        if needle not in css_u or needle not in xaml_u or dart_needle not in dart_u:
            return False
    return True


def build(tokens_path: Path) -> tuple[dict[str, str], dict]:
    raw = json.loads(tokens_path.read_text(encoding="utf-8"))
    resolved = resolve_tokens(raw)
    problems = validate(resolved)
    if problems:
        raise TokenError("invalid tokens: " + "; ".join(problems))
    css = render_css(resolved)
    tailwind = render_tailwind(resolved)
    xaml = render_xaml(resolved, dark=False)
    xaml_dark = render_xaml(resolved, dark=True) if resolved.get("dark") else None
    dart = render_dart(resolved)
    report = {
        "contrast": contrast_report(resolved),
        "parity_ok": parity_check(resolved, css, xaml, dart),
        "tokens_resolved": len(flatten_colors(resolved)),
        "dark_defined": bool(resolved.get("dark")),
    }
    outputs = {
        "tokens.css": css,
        "tailwind.css": tailwind,
        "Theme.xaml": xaml,
        "app_theme.dart": dart,
        "tokens.resolved.json": json.dumps(resolved, ensure_ascii=False, indent=2) + "\n",
    }
    if xaml_dark:
        outputs["Theme.Dark.xaml"] = xaml_dark
    return outputs, report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build design tokens into CSS/WPF/Flutter outputs.")
    parser.add_argument("--tokens", required=True, help="tokens.json input")
    parser.add_argument("--out-dir", default=None, help="Output directory (skip with --check)")
    parser.add_argument("--check", action="store_true", help="Validate + contrast + parity only, write nothing")
    args = parser.parse_args(argv)

    tokens_path = Path(args.tokens)
    if not tokens_path.is_file():
        print(f"error: tokens file not found: {tokens_path}", file=sys.stderr)
        return 2
    try:
        outputs, report = build(tokens_path)
    except (TokenError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    contrast_ok = all(c["pass"] for c in report["contrast"])
    for c in report["contrast"]:
        mark = "PASS" if c["pass"] else "FAIL"
        print(f"[{mark}] contrast {c['context']}: {c['pair']} = {c['ratio']} (required >= {c['required']})")
    print(f"[{'PASS' if report['parity_ok'] else 'FAIL'}] cross-platform parity "
          f"({report['tokens_resolved']} colors in CSS/XAML/Dart)")

    if args.check:
        return 0 if (contrast_ok and report["parity_ok"]) else 1

    out_dir = Path(args.out_dir or "design-tokens-out")
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, text in outputs.items():
        (out_dir / name).write_text(text, encoding="utf-8")
    (out_dir / "build-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"token_build: wrote {len(outputs)} files -> {out_dir}")
    return 0 if (contrast_ok and report["parity_ok"]) else 1


if __name__ == "__main__":
    sys.exit(main())
