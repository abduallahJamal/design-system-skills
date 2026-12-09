---
description: Build design tokens into CSS/WPF/Flutter outputs with contrast + parity gates
argument-hint: "[tokens.json]"
---

Load the `design-tokens` skill and follow it exactly.

Target: $ARGUMENTS

```bash
python3 skills/design-tokens/scripts/token_build.py --tokens <tokens.json> --check
python3 skills/design-tokens/scripts/token_build.py --tokens <tokens.json> --out-dir design-tokens-out
```

Quote the contrast table and parity verdict in your reply. Never hand-patch
a generated output — fix tokens.json and regenerate.
