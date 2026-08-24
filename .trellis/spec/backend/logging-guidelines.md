# Logging Guidelines

> How progress and errors are reported in this project.

---

## Overview

There is no log shipping and no structured logging. Output goes to the
console only. Two coexisting styles match two script generations:

1. **`print()` progress output** — `build.py` and all of `src/`.
2. **`logging` module** — `split.py` only.
3. **stderr `print()`** — `scripts/check_upstream.py` (CI context).

Follow the dominant style of the file you touch. Do not convert one style to
the other as a side effect.

---

## Conventions by Context

### Build pipeline (`build.py`, `src/*`)

Plain `print()`. A build banner line starts each font, then indented step
lines (`build.py:49-96`):

```python
print(f"\nBuilding {config.family_name_compact}-{style}...")
...
print("  Scaling NerdFont icons...")
```

Two-space indent marks a sub-step under the current banner. Keep that visual
hierarchy when adding steps.

### Web splitting (`split.py`)

Standard library logging, module-level logger, configured once in `main()`:

```python
logger = logging.getLogger(__name__)            # split.py:16
...
logging.basicConfig(level=logging.INFO, format="%(message)s")   # split.py:223
```

Rules: never call `basicConfig` outside `main()`; keep `format="%(message)s"`
so lines stay plain.

### CI scripts (`scripts/`)

Normal progress via `print()`; failures via `print(..., file=sys.stderr)`
(`check_upstream.py:51-55`) because GitHub Actions captures job summaries
from stdout.

---

## What to Log

Facts a maintainer needs to judge a build:

- File paths being read and written (`src/merge.py:75-78`,
  `build.py:96`).
- Counts: glyphs found / added / unexpected
  (`src/merge.py:87,157`, `src/utils.py:145-153`).
- Computed scale factors with enough precision to reproduce
  (`src/merge.py:121`).
- One line per completed artifact (`Saved: {output_path}`).

---

## What NOT to Log

- Token values: `GH_TOKEN` / `GITHUB_TOKEN` are read into headers only
  (`check_upstream.py:42-44`). Never print them or echo full request headers.
- Full font dumps or per-glyph listings beyond the first-10 sample used by
  `verify_glyph_width` (`src/utils.py:148-150`).
- No secrets exist elsewhere in this repo; do not add config that would need
  redaction.

---

## Log Levels (when using `logging`)

| Level | Use | Example |
|-------|-----|---------|
| `INFO` | Normal progress, one line per action | `logger.info(f"Splitting font: {font_path}")` (`split.py:115`) |
| `ERROR` | Failure about to be re-raised | `logger.error(f"Failed to split {font_name}: {e.stderr}")` (`split.py:135`) |

No `DEBUG`/`WARNING` usage exists today. Add levels only if a real need
appears; otherwise stay at INFO.
