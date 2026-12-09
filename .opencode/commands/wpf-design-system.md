---
description: Generate WPF ResourceDictionaries from design tokens
argument-hint: "[tokens.json]"
---

Load the `wpf-design-system` skill (and `design-tokens` first) and follow them exactly.

Target: $ARGUMENTS

```bash
python3 skills/design-tokens/scripts/token_build.py --tokens <tokens.json> --check
python3 skills/wpf-design-system/scripts/build_wpf.py --tokens <tokens.json> --out-dir Themes
```

Quote the App.xaml merge snippet and font caveat in your reply.
