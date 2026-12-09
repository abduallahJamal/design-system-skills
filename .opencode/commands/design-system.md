---
description: Plan and build a complete design system (tokens + all platforms)
argument-hint: "[brand name] [--preset teal|navy|plum]"
---

Load the `design-system` router skill and follow it exactly.

Intake: $ARGUMENTS

1. Scaffold: `python3 skills/design-system/scripts/plan_design_system.py --preset <preset> --name "<brand>" --out brand-tokens.json`
2. Prove: `python3 skills/design-tokens/scripts/token_build.py --tokens brand-tokens.json --check`
3. Adapters (only the platforms asked for): build_styleguide.py / build_wpf.py / build_flutter.py
4. Report gates + open the styleguide check. Never hand-edit generated outputs.
