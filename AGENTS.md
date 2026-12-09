# AGENTS.md — design-system-skills

Instructions for any coding agent working in this repository.

## Layout law

- `skills/<skill-name>/` is the **only canonical source** (depth-1 flat).
  Copies under `.opencode/skills/`, `.claude/skills/`, `.agents/skills/`,
  `.dsh/skills/` are generated mirrors — regenerate with
  `python3 scripts/sync-platforms.py`, never hand-edit.

## Token law (do not weaken)

- `tokens.json` is the single source of truth. Generated CSS/XAML/Dart files
  are build artifacts: regenerate them, never hand-edit.
- Semantic aliases reference color scales (`"{color.brand.600}"`); scales hold
  hex only. Changing a semantic key breaks every adapter loudly (parity gate).
- Contrast gate (T2) is not optional: fix failing pairs by remapping tokens,
  never by exempting pairs or lowering thresholds.
- Web output uses logical CSS properties only (`margin-inline-*`, `text-align: start`);
  physical left/right in component CSS fails review (T4).

## Verify before claiming done

```bash
python3 scripts/sync-platforms.py   # if you touched a canonical skill
python3 scripts/validate.py         # must print ALL CHECKS PASSED
```

## Waves

Delivered in waves: 1) `design-tokens` + `web-design-system`,
2) `wpf-design-system` + `mobile-design-system`, 3) `design-system` router.
Each wave ends committed, pushed, CI green.
