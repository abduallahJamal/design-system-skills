[![design-system-skills — One token source, every platform: Web · WPF · Flutter](assets/banner.svg)](assets/banner.svg)

**One `tokens.json` is the single source of truth for your design — colors, Arabic-first typography, spacing, radius, shadows, motion — and every platform is generated from it: CSS/Tailwind for web, XAML ResourceDictionaries for WPF, Dart themes for Flutter. Agent Skills for OpenCode, Claude Code, Codex CLI, and DeepSeek Harness (`dsh`).**

> Complete suite (5 skills): `design-tokens` · `web-design-system` · `wpf-design-system` · `mobile-design-system` · `design-system` router.

[![CI](https://github.com/abduallahJamal/design-system-skills/actions/workflows/validate.yml/badge.svg?label=CI)](https://github.com/abduallahJamal/design-system-skills/actions/workflows/validate.yml) [![Skills](https://img.shields.io/badge/Skills-5-8250DF?style=flat-square)](#the-skills) [![Core](https://img.shields.io/badge/Core-Python%203.9%2B%20stdlib%20only-3776AB?style=flat-square)](#installation) [![Languages](https://img.shields.io/badge/Languages-Arabic%20RTL%20%2F%20English%20LTR-8B5E00?style=flat-square)](#native-arabic--english) [![OpenCode](https://img.shields.io/badge/OpenCode-ready-111827?style=flat-square)](#installation) [![Claude Code](https://img.shields.io/badge/Claude%20Code-ready-D97757?style=flat-square)](#installation) [![Codex CLI](https://img.shields.io/badge/Codex%20CLI-ready-10A37F?style=flat-square)](#installation) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE) [![Arabic Docs](https://img.shields.io/badge/%D9%85%D8%B3%D8%AA%D9%86%D8%AF%D8%A7%D8%AA%20%D8%A7%D9%84%D8%B9%D8%B1%D8%A8%D9%8A%D8%A9-1E2F83?style=flat-square)](README.ar.md)

**🇬🇧 English** · **[🇪🇬 العربية](README.ar.md)**

---

## 📌 Why One Token Source?

Products with a website, a WPF desktop app, and a mobile app usually carry three divergent copies of the palette and type scale — and they drift apart silently. Fixing a brand color means hunting it down in CSS, XAML, and Dart by hand.

`design-system-skills` makes drift structurally impossible: values live **once** in `tokens.json` (scales → semantic aliases → platforms). Change a token, regenerate everything, and the parity gate proves every platform still describes the same design.

## 🧩 The Skills

| Skill | Role | Bundled Python CLI | Deterministic Core |
| :--- | :--- | :--- | :--- |
| **[`design-tokens`](skills/design-tokens/SKILL.md)** | Token schema (colors, semantics, Arabic-first type, spacing, radius, shadow, motion, dark) + builder | `token_build.py` | Reference resolver + WCAG contrast (T2) + cross-platform parity (T3), stdlib only |
| **[`web-design-system`](skills/web-design-system/SKILL.md)** | Tokens → self-contained styleguide page + web components (RTL + dark) | `build_styleguide.py` | Logical-properties CSS (T4), zero-hardcoded-hex scan (T5) |
| **[`wpf-design-system`](skills/wpf-design-system/SKILL.md)** | Tokens → WPF ResourceDictionaries (light+dark) + implicit control styles | `build_wpf.py` | XAML generation + well-formedness/parity checks |
| **[`mobile-design-system`](skills/mobile-design-system/SKILL.md)** | Tokens → Flutter `AppColors` + Material 3 `ThemeData` + fonts snippet | `build_flutter.py` | Dart generation + value parity checks |
| **[`design-system`](skills/design-system/SKILL.md)** router | Intake (brand/platforms) → scaffold tokens → run adapters → report | `plan_design_system.py` | Preset scaffolding verified through token_build |

---

## 🛡️ The Gates (T1–T5)

| Gate | Inspection | Engine |
| :--- | :--- | :--- |
| `T1` | Schema + reference integrity (no missing/cyclic `{path}` refs, hex-only scales) | `token_build.py` |
| `T2` | WCAG contrast ≥ 4.5 on semantic text pairs, light **and** dark | `token_build.py` |
| `T3` | Cross-platform parity — every resolved color present in CSS, XAML and Dart | `token_build.py` |
| `T4` | RTL correctness — logical CSS properties only, Arabic section mirrors | Styleguide audit |
| `T5` | Zero hardcoded hex outside the token block in component/generated code | Styleguide scan |

---

## 🚀 Installation

Requires `Python 3.9+` only (standard library — no pip dependencies):

```
git clone https://github.com/abduallahJamal/design-system-skills.git
cd design-system-skills

# Install all skills globally across all 4 harnesses
./install.sh --all --global

# Or install into a single project workspace
./install.sh --all --project /path/to/your-project
```

**Windows PowerShell:**

```
.\install.ps1 --target all --scope global
```

---

## 🧪 End-to-End Quickstart (Bundled Example Brand)

[`examples/brand-tokens.json`](examples/brand-tokens.json) is a complete teal brand identity ("Noor") with light + dark semantics:

```
# 0. Or scaffold your own brand tokens from a preset (teal / navy / plum)
python3 skills/design-system/scripts/plan_design_system.py --preset teal --name "My Brand" --out my-tokens.json

# 1. Validate + build tokens for every platform (expect: contrast 10/10 PASS, parity PASS)
python3 skills/design-tokens/scripts/token_build.py --tokens examples/brand-tokens.json --check
python3 skills/design-tokens/scripts/token_build.py --tokens examples/brand-tokens.json --out-dir design-tokens-out

# 2. Generate the web styleguide and open it in a browser (dark toggle + Arabic RTL section inside)
python3 skills/web-design-system/scripts/build_styleguide.py \
  --tokens-css design-tokens-out/tokens.css \
  --tokens examples/brand-tokens.json --out styleguide.html

# 3. Generate WPF dictionaries + Flutter theme from the same tokens
python3 skills/wpf-design-system/scripts/build_wpf.py --tokens examples/brand-tokens.json --out-dir Themes
python3 skills/mobile-design-system/scripts/build_flutter.py --tokens examples/brand-tokens.json --out-dir lib/theme

# 4. Full deterministic validation
python3 scripts/validate.py
```

A pre-generated styleguide ships at [`examples/sample-output/styleguide.html`](examples/sample-output/styleguide.html) — open it directly to see the system.

---

## 🛠️ Multi-Harness Compatibility Matrix

| Agent Harness | Project Path | Global Path | Invocation |
| --- | --- | --- | --- |
| **OpenCode** | `.opencode/skills/` | `~/.config/opencode/skills/` | `/design-tokens`, `/web-design-system`, … |
| **Claude Code** | `.claude/skills/` | `~/.claude/skills/` | `/design-tokens`, … + `.claude-plugin/` |
| **OpenAI Codex CLI** | `.agents/skills/` & `.codex/skills/` | `~/.agents/skills/` & `~/.codex/skills/` | `$design-tokens`, … (`agents/openai.yaml`) |
| **DeepSeek Harness (`dsh`)** | `.dsh/skills/` | `~/.dsh/skills/` | `skill({ name })` / Palette |

---

## 📂 Repository Structure

```
design-system-skills/
├── assets/banner.svg
├── requirements.txt                     # stdlib-only core (comments)
├── skills/                              # Canonical depth-1 flat skills source
│   ├── design-tokens/                   # SKILL.md + scripts/token_build.py (Wave 1)
│   │   ├── references/token-schema.md
│   │   └── agents/openai.yaml
│   ├── web-design-system/               # SKILL.md + scripts/build_styleguide.py (Wave 1)
│   │   ├── references/components.md
│   │   └── agents/openai.yaml
│   ├── wpf-design-system/               # SKILL.md + scripts/build_wpf.py (Wave 2)
│   │   ├── references/wpf-mapping.md
│   │   └── agents/openai.yaml
│   ├── mobile-design-system/            # SKILL.md + scripts/build_flutter.py (Wave 2)
│   │   ├── references/flutter-mapping.md
│   │   └── agents/openai.yaml
│   └── design-system/                   # Router SKILL.md + scripts/plan_design_system.py (Wave 3)
│       ├── references/intake-checklist.md
│       └── agents/openai.yaml
├── examples/
│   ├── brand-tokens.json                # Complete example brand (light + dark)
│   └── sample-output/styleguide.html    # Pre-generated styleguide (open it!)
├── .opencode/ .claude/ .agents/ .dsh/   # SHA-256 synchronized multi-harness skill trees
├── scripts/
│   ├── sync-platforms.py                # Mirror canonical skills → 4 harness trees
│   └── validate.py                      # Frontmatter, hash parity & per-skill e2e CI suite
└── install.sh / install.py / install.ps1
```

---

## 🌍 Native Arabic & English

Typography stacks are Arabic-first (IBM Plex Sans Arabic → IBM Plex Sans → Segoe UI), the generated styleguide includes a fully mirrored RTL section, and all component CSS uses logical properties so the same classes render correctly in both directions. Documentation ships in both languages.

## 🙏 Acknowledgments

Same portable Agent Skills format as [`abduallahJamal/book-studio-skills`](https://github.com/abduallahJamal/book-studio-skills), [`abduallahJamal/doc-pack-audit`](https://github.com/abduallahJamal/doc-pack-audit), [`abduallahJamal/doc-format-skills`](https://github.com/abduallahJamal/doc-format-skills), and [`abduallahJamal/resurrection-skills`](https://github.com/abduallahJamal/resurrection-skills).

## 📄 License

Released under the [MIT License](LICENSE).
