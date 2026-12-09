---
description: Generate Flutter theme (app_theme.dart) from design tokens
argument-hint: "[tokens.json]"
---

Load the `mobile-design-system` skill (and `design-tokens` first) and follow them exactly.

Target: $ARGUMENTS

```bash
python3 skills/design-tokens/scripts/token_build.py --tokens <tokens.json> --check
python3 skills/mobile-design-system/scripts/build_flutter.py --tokens <tokens.json> --out-dir lib/theme
```

Quote AppColors count, dark presence, and the fonts-snippet steps.
