# Directory Structure

> How code is organized in this project.

---

## Overview

This project is a Python font-merge toolchain, not a server backend. The
"backend" layer means the Python build pipeline. It merges English glyphs from
Maple Mono NF with CJK glyphs from LXGW Bright Code GB into the `MapleBright`
font family with a 2:1 width ratio (CJK 1200 / English 600 FUnit).

Two root scripts are user-facing entry points. All reusable logic lives in the
`src/` package. There is no web framework and no API layer.

---

## Directory Layout

```
.
├── build.py                    # Entry: merge fonts -> output/fonts/*.ttf
├── split.py                    # Entry: split built TTFs -> output/split/ woff2 subsets (needs cn-font-split)
├── src/
│   ├── __init__.py
│   ├── config.py               # FontConfig dataclass; ALL constants live here
│   ├── merge.py                # Core glyph merge, NerdFont icon scaling, CJK centering
│   └── utils.py                # TTFont helpers: name table writes, CJK checks, width verification
├── scripts/
│   └── check_upstream.py       # CI-only helper: compare upstream font releases, emit GITHUB_OUTPUT vars
├── fonts/                      # Source .ttf files (tracked in git)
├── output/                     # Generated artifacts (gitignored, never edit by hand)
│   ├── fonts/                  # Built TTFs
│   └── split/                  # Web subsets + result.css + all.css
├── verify-2-1.html             # Manual browser check of the 2:1 ratio
├── verify-2-1-split.html       # Same check for split web fonts
├── resources/                  # Images used by docs
├── pyproject.toml              # uv/hatchling project config
├── Dockerfile                  # Container build wrapper around build.py
└── .github/workflows/
    └── auto-build.yml          # Daily cron: upstream check -> build -> GitHub Release
```

Git tracks `fonts/*.ttf` via a whitelist exception (`!fonts/*.ttf` in
`.gitignore`); every other `.ttf` and all of `output/` are ignored.

---

## Module Organization

### Entry scripts vs library modules

Root scripts own I/O concerns. Library modules stay pure.

- Root script (`build.py`, `split.py`): `argparse`, `sys.exit`, `print`
  progress output, `logging.basicConfig`. Each starts with a path bootstrap so
  `src` imports work from any cwd:
  ```python
  sys.path.insert(0, str(Path(__file__).parent))  # build.py:23, split.py:12
  from src.config import FontConfig
  ```
- Library module (`src/*`): functions take `TTFont` objects or paths plus a
  `FontConfig`, return values, and raise exceptions. They never call
  `sys.exit`, never parse args, never configure logging.

### Where new code goes

| Change | Location |
|--------|----------|
| New constant, weight mapping, Unicode range | `FontConfig` in `src/config.py` |
| Glyph table transformation | `src/merge.py` |
| Reusable TTFont helper (names, metrics) | `src/utils.py` |
| New CLI command | New root script following the `build.py` shape |
| CI-side repo automation | `scripts/`, invoked from `.github/workflows/auto-build.yml` |

---

## Naming Conventions

- Modules and functions: `snake_case` (`check_cn_font_split_installed`,
  `verify_glyph_width`).
- Every module opens with a one-line docstring (`"""Utility functions for font
  manipulation."""`, `src/utils.py:1`).
- Functions carry full type hints and Google-style docstrings with `Args:` /
  `Returns:` / `Raises:` sections (see `src/utils.py:123-135`).
- Font file names follow `<Family>-<Style>.ttf` for outputs
  (`MapleBright-MediumItalic.ttf`) and match the exact asset names downloaded
  by CI (`MapleMono-NF-Regular.ttf`, `LXGWBrightGB-Regular.ttf`).

---

## Known Naming Drift

The project was renamed to MapleBright but legacy names survive in metadata.
Current reality:

- Output family name: `MapleBright` (`family_name` in `src/config.py:12`).
- Legacy strings still present: pyproject name `jetbrains-lxgw-nerd-mono`,
  README title "JetBrainsLxgwNerdMono", docstrings in `src/config.py:1` and
  `src/merge.py:1`.

Treat `FontConfig.family_name` as the source of truth for anything written
into font binaries. Do not rename metadata/docstrings unless the task says so.

---

## Reference Examples

- Cleanest entry-point shape: `build.py` (argparse with epilog examples,
  early validation, sequential or `ProcessPoolExecutor` path).
- Cleanest library shape: `src/utils.py` (typed, documented, raises on error).
