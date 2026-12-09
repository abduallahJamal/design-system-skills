---
description: Generate a token-driven styleguide page for web/HTML
argument-hint: "[tokens.json]"
---

Load the `web-design-system` skill (and `design-tokens` first) and follow them exactly.

Target: $ARGUMENTS

```bash
python3 skills/design-tokens/scripts/token_build.py --tokens <tokens.json> --out-dir design-tokens-out
python3 skills/web-design-system/scripts/build_styleguide.py \
  --tokens-css design-tokens-out/tokens.css --tokens <tokens.json> --out styleguide.html
```

Open the styleguide, verify dark toggle + RTL section, and report the T4/T5 audit.
