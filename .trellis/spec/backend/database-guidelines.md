# Database Guidelines

> Persistence model for this project.

---

## Overview

This project has **no database, no ORM, and no migrations**. It is a
stateless build pipeline. All persistence is binary font files on disk plus
one external state source: upstream GitHub releases.

Do not introduce databases, caches, ORMs, or pickle state without an explicit
user request.

---

## State Model

| State | Location | Owner code |
|-------|----------|------------|
| Source fonts (read-only inputs) | `fonts/*.ttf` | Downloaded by CI per `.github/workflows/auto-build.yml` |
| Build outputs (regenerable) | `output/fonts/*.ttf` | `build.py` |
| Web subsets (regenerable) | `output/split/` | `split.py` |
| Pipeline configuration | `FontConfig` dataclass defaults | `src/config.py:8` |

Everything under `output/` is disposable. Any change must remain reproducible
from `fonts/` alone by running `uv run python build.py`.

---

## Style-to-File Mapping (the only "schema")

`FontConfig.weight_mapping` (`src/config.py:47-56`) maps each style key to
`(en_source_file, cn_source_file, display_name)`:

```python
"Regular": ("MapleMono-NF-Regular.ttf", "LXGWBrightGB-Regular.ttf", "Regular"),
```

Rules:

- Adding a style means adding exactly one entry here; nothing else hardcodes
  file names.
- Style keys are matched by substring against output file names elsewhere
  (`split.py:97-103`). Sort keys by length descending when matching so
  `"MediumItalic"` wins over `"Medium"`.

---

## External State: Upstream Releases

`scripts/check_upstream.py` queries two upstream repos through the GitHub REST
API with `urllib.request` (no requests/httpx dependency):

- `subframe7536/maple-font`, asset `MapleMono-NF.zip`
- `lxgw/LxgwBright`, asset `LXGWBrightGB.7z` (not `LxgwBright-Code`, whose archive
  has `LXGWBrightCodeGB-*` files and no Medium weight)

Auth uses the `GH_TOKEN` or `GITHUB_TOKEN` env var
(`scripts/check_upstream.py:42-44`). Our release tag encodes both upstream
versions combined as `<maple_version>-<lxgw_version>` and is parsed by
`parse_our_tag` (`scripts/check_upstream.py:109-122`).

Environment flags are limited to `GH_TOKEN`/`GITHUB_TOKEN` and `FORCE_BUILD`.
All other configuration lives in code constants, not env vars.

---

## Common Mistakes

- Hand-editing files under `output/` — they are regenerated and gitignored.
- Assuming JetBrains Mono / LXGW WenKai Mono sources — sources switched to
  Maple Mono NF + LXGW Bright Code GB; trust `weight_mapping`, not the README.
- Adding a dependency for HTTP or storage — stdlib `urllib` and plain files
  cover current needs.
