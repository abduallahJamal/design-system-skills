# Contributing

## Rules of the repo

1. **Canonical source is `skills/<skill-name>/`** — never edit harness mirrors
   (`.opencode/`, `.claude/`, `.agents/`, `.dsh/`) by hand. Edit canonical, then
   run `python3 scripts/sync-platforms.py`.
2. **Tokens are the only place values live.** Generated CSS/XAML/Dart must never
   be hand-patched; change `tokens.json` and regenerate (gate T5 scans for
   hardcoded hex outside token blocks).
3. **Every generator ships a gate.** Contrast (T2), parity (T3), logical-property
   RTL audit (T4) — if a check can't be mechanical, it goes in the skill's
   report contract as a manual verification step.
4. **Core stays stdlib-only.** No pip dependencies for token_build, styleguide,
   WPF or Flutter generation.

## Before opening a PR

```bash
python3 scripts/sync-platforms.py
python3 scripts/validate.py   # must print ALL CHECKS PASSED
```

## Adding a platform adapter

New adapter = new skill folder: `SKILL.md` (portable frontmatter), `scripts/`
generator consuming `tokens.resolved.json` or `tokens.json`, `references/`,
`agents/openai.yaml`, a `.opencode/commands/` file, a README table row in both
languages, and a guarded e2e check in `scripts/validate.py`.
