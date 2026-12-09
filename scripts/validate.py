#!/usr/bin/env python3
"""Deterministic validation suite for design-system-skills (CI gate).

Per skill present under skills/:
  1. Frontmatter: no BOM, parses, name matches folder, description sane.
  2. SKILL.md relative references exist.
  3. Mirror parity: harness copies SHA-256 identical to canonical trees.
  4. End-to-end CLI runs with output assertions:
     - design-tokens: brand tokens --check + build (contrast, parity, outputs)
     - web-design-system: styleguide build + T5 hex scan + T4 logical-props scan
     - wpf-design-system (when present): XAML parses, brushes present, dark file
     - mobile-design-system (when present): Dart theme contains AppColors/AppTheme
     - design-system router (when present): preset scaffold passes token_build --check
  5. README guard: relative banner path, no absolute repo raw/blob links.

Exit 0 only if every check passes. Standard library only.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / "skills"
EXAMPLES = ROOT / "examples"
MIRROR_ROOTS = [
    ROOT / ".opencode" / "skills",
    ROOT / ".claude" / "skills",
    ROOT / ".agents" / "skills",
    ROOT / ".dsh" / "skills",
]
FAILURES: list[str] = []


def check(label: str, ok: bool, detail: str = "") -> None:
    print(f"[{'PASS' if ok else 'FAIL'}] {label}" + (f" -- {detail}" if detail and not ok else ""))
    if not ok:
        FAILURES.append(label)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def tree_hashes(base: Path) -> dict[str, str]:
    return {
        str(p.relative_to(base)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(base.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
    }


def canonical_skills():
    return sorted(p for p in SKILLS_ROOT.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md does not start with a --- fence")
    block = text.split("---\n", 2)[1]
    fields: dict[str, str] = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


def check_readme_links() -> None:
    for name in ("README.md", "README.ar.md"):
        path = ROOT / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        bad = re.findall(r"\]\(/(?:[\w.-]+/){2}(?:raw|blob)/", text)
        check(f"{name}: no absolute repo raw/blob links (double-prefix guard)", not bad,
              f"found={bad[:3]}")
        check(f"{name}: banner uses relative path", "(assets/banner.svg)" in text)


def check_frontmatter(skill_dir: Path) -> None:
    raw = (skill_dir / "SKILL.md").read_bytes()
    check(f"{skill_dir.name}: frontmatter no BOM", not raw.startswith(b"\xef\xbb\xbf"))
    text = raw.decode("utf-8")
    try:
        fm = parse_frontmatter(text)
    except ValueError as exc:
        check(f"{skill_dir.name}: frontmatter parses", False, str(exc))
        return
    check(f"{skill_dir.name}: name matches folder", fm.get("name") == skill_dir.name,
          f"name={fm.get('name')!r}")
    desc = fm.get("description", "")
    check(f"{skill_dir.name}: description 120-1024 chars, one line",
          120 <= len(desc) <= 1024 and "\n" not in desc, f"len={len(desc)}")
    for rel in sorted(set(re.findall(r"\]\(([^)]+)\)", text))):
        if rel.startswith(("http", "#", "/")):
            continue
        check(f"{skill_dir.name}: reference exists {rel}", (skill_dir / rel).is_file())


def check_tokens(tmp: Path) -> Path | None:
    skill = SKILLS_ROOT / "design-tokens"
    brand = EXAMPLES / "brand-tokens.json"
    proc = run([sys.executable, str(skill / "scripts" / "token_build.py"),
                "--tokens", str(brand), "--check"])
    check("tokens e2e: --check exit 0 (contrast + parity)", proc.returncode == 0,
          proc.stdout[-300:] + proc.stderr[-300:])
    out = tmp / "tokens-out"
    proc = run([sys.executable, str(skill / "scripts" / "token_build.py"),
                "--tokens", str(brand), "--out-dir", str(out)])
    check("tokens e2e: build exit 0", proc.returncode == 0, proc.stderr.strip()[:300])
    if proc.returncode != 0:
        return None
    for name in ("tokens.css", "tailwind.css", "Theme.xaml", "Theme.Dark.xaml",
                 "app_theme.dart", "tokens.resolved.json", "build-report.json"):
        check(f"tokens e2e: output {name} written", (out / name).is_file())
    report = json.loads((out / "build-report.json").read_text(encoding="utf-8"))
    check("tokens e2e: parity_ok", report["parity_ok"] is True)
    check("tokens e2e: all contrast pairs pass",
          bool(report["contrast"]) and all(c["pass"] for c in report["contrast"]))
    return out


def check_web(tmp: Path, tokens_out: Path | None) -> None:
    skill = SKILLS_ROOT / "web-design-system"
    if tokens_out is None:
        check("web e2e: tokens output available", False, "token build failed earlier")
        return
    guide = tmp / "styleguide.html"
    proc = run([sys.executable, str(skill / "scripts" / "build_styleguide.py"),
                "--tokens-css", str(tokens_out / "tokens.css"),
                "--tokens", str(EXAMPLES / "brand-tokens.json"),
                "--out", str(guide)])
    check("web e2e: styleguide build exit 0", proc.returncode == 0,
          proc.stderr.strip()[:300])
    if proc.returncode != 0:
        return
    text = guide.read_text(encoding="utf-8")
    css_match = re.search(r"<style>(.*?)</style>", text, re.S)
    css = css_match.group(1) if css_match else ""
    stripped = re.sub(r":root \{[^}]*\}", "", css)
    stripped = re.sub(r'\[data-theme="dark"\] \{[^}]*\}', "", stripped)
    hexes = re.findall(r"#[0-9a-fA-F]{3,8}\b", stripped)
    check("web e2e: T5 no hardcoded hex outside token blocks", not hexes, str(hexes[:5]))
    physical = re.findall(r"(?:margin|padding|border)-(?:left|right)\s*:", stripped)
    check("web e2e: T4 no physical left/right props in components", not physical, str(physical[:5]))
    check("web e2e: dark toggle + RTL section present",
          'data-theme' in text and 'dir="rtl"' in text)


def check_wpf(tmp: Path) -> None:
    skill = SKILLS_ROOT / "wpf-design-system"
    out = tmp / "wpf-out"
    proc = run([sys.executable, str(skill / "scripts" / "build_wpf.py"),
                "--tokens", str(EXAMPLES / "brand-tokens.json"), "--out-dir", str(out)])
    check("wpf e2e: build exit 0", proc.returncode == 0, proc.stderr.strip()[:300])
    if proc.returncode != 0:
        return
    xaml = out / "Theme.xaml"
    check("wpf e2e: Theme.xaml + Theme.Dark.xaml written",
          xaml.is_file() and (out / "Theme.Dark.xaml").is_file())
    if not xaml.is_file():
        return
    root_el = ET.fromstring(xaml.read_text(encoding="utf-8"))
    check("wpf e2e: root is ResourceDictionary",
          root_el.tag.rsplit("}", 1)[-1] == "ResourceDictionary", root_el.tag)
    keys = {el.get("{http://schemas.microsoft.com/winfx/2006/xaml}Key") for el in root_el.iter()}
    check("wpf e2e: PrimaryBrush present", "PrimaryBrush" in keys, str(sorted(k for k in keys if k)[:8]))


def check_mobile(tmp: Path) -> None:
    skill = SKILLS_ROOT / "mobile-design-system"
    out = tmp / "flutter-out"
    proc = run([sys.executable, str(skill / "scripts" / "build_flutter.py"),
                "--tokens", str(EXAMPLES / "brand-tokens.json"), "--out-dir", str(out)])
    check("mobile e2e: build exit 0", proc.returncode == 0, proc.stderr.strip()[:300])
    if proc.returncode != 0:
        return
    dart = out / "app_theme.dart"
    check("mobile e2e: app_theme.dart written", dart.is_file())
    if not dart.is_file():
        return
    text = dart.read_text(encoding="utf-8")
    check("mobile e2e: AppColors + AppTheme present",
          "class AppColors" in text and "class AppTheme" in text)
    check("mobile e2e: brand color value present", "0xFF1B7A67" in text.upper())


def check_router(tmp: Path) -> None:
    skill = SKILLS_ROOT / "design-system"
    scaffold = tmp / "scaffold-tokens.json"
    proc = run([sys.executable, str(skill / "scripts" / "plan_design_system.py"),
                "--preset", "teal", "--name", "Test Brand", "--out", str(scaffold)])
    check("router e2e: scaffold exit 0", proc.returncode == 0, proc.stderr.strip()[:300])
    if proc.returncode != 0:
        return
    tokens_script = SKILLS_ROOT / "design-tokens" / "scripts" / "token_build.py"
    proc = run([sys.executable, str(tokens_script), "--tokens", str(scaffold), "--check"])
    check("router e2e: scaffolded tokens pass token_build --check", proc.returncode == 0,
          proc.stdout[-300:] + proc.stderr[-200:])


def main() -> int:
    check_readme_links()
    skills = canonical_skills()
    check("at least one canonical skill present", len(skills) >= 1,
          f"found={[s.name for s in skills]}")

    for skill_dir in skills:
        check_frontmatter(skill_dir)
        source = tree_hashes(skill_dir)
        for mirror_root in MIRROR_ROOTS:
            mirror = mirror_root / skill_dir.name
            check(f"mirror parity: {mirror.relative_to(ROOT)}",
                  mirror.is_dir() and tree_hashes(mirror) == source)

    if (SKILLS_ROOT / "design-tokens").is_dir():
        with tempfile.TemporaryDirectory() as tmp_name:
            tmp = Path(tmp_name)
            tokens_out = check_tokens(tmp)
            if (SKILLS_ROOT / "web-design-system").is_dir():
                check_web(tmp, tokens_out)
            if (SKILLS_ROOT / "wpf-design-system").is_dir():
                check_wpf(tmp)
            if (SKILLS_ROOT / "mobile-design-system").is_dir():
                check_mobile(tmp)
            if (SKILLS_ROOT / "design-system").is_dir():
                check_router(tmp)

    print()
    if FAILURES:
        print(f"VALIDATION FAILED: {len(FAILURES)} check(s): {FAILURES}")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
