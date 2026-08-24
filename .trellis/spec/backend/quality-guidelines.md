# Quality Guidelines

> Code quality standards for this project.

---

## Overview

Python >= 3.10 (`pyproject.toml:6`), managed with **uv**. One runtime
dependency: `fonttools>=4.47.0`. Build backend is hatchling; the wheel
packages only `src/`.

Standard commands:

```bash
uv sync                        # install deps
uv run python build.py         # build all styles (add --parallel N for workers)
uv run python split.py         # web subsets (needs npm i -g cn-font-split)
```

There is **no linter, formatter config, or unit test suite** in the repo.
Quality comes from verification built into the pipeline plus manual checks
below.

---

## Required Patterns

### Type hints and docstrings on every function

All signatures are typed; public functions carry Google-style docstrings
(`src/utils.py:123-135`). New code uses modern union syntax `str | None`
(`src/utils.py:124`); older modules use `typing.Optional/Tuple`. Do not
mass-migrate old syntax; match the file you edit.

### All constants live in FontConfig

Widths, ranges, weight mapping, family names — one home:
`src/config.py`. Functions receive a `FontConfig`; they do not define magic
numbers. The 2:1 ratio contract is `en_width=600`, `cn_width=1200`
(`src/config.py:17-18`).

### Verify after every width-changing transform

Any code that changes glyph metrics must be followed by
`verify_glyph_width(font, expected_widths)` where widths come from the config
(`build.py:80-89`). Accepted widths must stay exactly `{600, 1200}` plus 0.

### Deep-copy glyphs across fonts

When copying a glyph into another font:

```python
glyph = copy.deepcopy(cn_glyf[glyph_name])   # src/merge.py:134-138
```

Two documented traps from `src/merge.py`:

- Index with `glyf[name]`, not `glyf.glyphs[name]` — the latter returns an
  undecompiled glyph without a usable `coordinates` attribute.
- Always `deepcopy` before insertion so the source font is never mutated.

After scaling, call `glyph.recalcBounds(glyf)` before saving
(`src/merge.py:144-149`).

### Complete name table writes

Font metadata goes through `set_font_name`/`update_font_names`
(`src/utils.py:8-102`) which writes NameIDs 0–17 on both Windows (platform 3)
and Mac (platform 1) subtables — Mac entries are required for macOS Font Book
validation (`src/utils.py:26-31`). Use these helpers; never write raw
`nameTable.setName` calls elsewhere.

---

## Forbidden Patterns

- Hardcoding advance widths, Unicode ranges, or font file names outside
  `FontConfig`.
- Editing anything under `output/` by hand.
- Adding dependencies for stdlib-covered needs (HTTP → `urllib`, see
  `scripts/check_upstream.py`).
- Swallowing exceptions silently (see [error-handling.md](./error-handling.md)).
- Substring-matching style keys without length-descending sort — `"Medium"`
  would shadow `"MediumItalic"` (`split.py:97-103`).
- Renaming output families via string literals — always route through
  `config.family_name` / `family_name_compact`.

---

## Testing Requirements

No pytest suite exists; CI has no test job. Verification protocol for any
change that affects font binaries:

1. `uv run python build.py` completes with no `Warning:` lines from
   `verify_glyph_width`.
2. Open `verify-2-1.html` against fresh output via
   `uv run python -m http.server 8000`; vertical bars align across CJK/EN
   lines (README "2:1 Ratio Verification").
3. For CSS/web changes: `uv run python split.py`, then check
   `output/split/<font>/index.html`.
4. Let the daily `.github/workflows/auto-build.yml` run pass on master.

Pure-refactor or docs-only changes need step 1 at most.

---

## Code Review Checklist

- Every changed line traces to the task; no drive-by refactors.
- Widths/ranges/names come from `FontConfig`; ratio still 2:1 after the change.
- New glyph-table code deep-copies, uses `glyf[name]`, recalcs bounds.
- Library code raises; CLI prints `Error:` + exits 1; nothing swallowed.
- New CLI flags follow `argparse` conventions of `build.py` (typed args,
  defaults pointing at real dirs, epilog examples).
- README updated only when behavior/user-facing commands change (note: README
  currently trails the MapleBright rename — fix it in the rename's own task,
  not incidentally).
