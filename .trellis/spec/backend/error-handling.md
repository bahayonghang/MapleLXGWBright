# Error Handling

> How errors are handled in this project.

---

## Overview

The codebase uses built-in exceptions only — there are no custom exception
classes. The rule is layer-based:

- **Library code** (`src/*`, helpers): `raise` a built-in exception with a
  descriptive message. Never exit, never print-and-return.
- **CLI entry points** (`main()` in root scripts): validate inputs early,
  print `Error: ...` and `sys.exit(1)`. Wrap the top-level call so one failure
  exits cleanly instead of dumping a traceback.

---

## Error Types

Built-ins only:

| Exception | Raised by | Meaning |
|-----------|-----------|---------|
| `ValueError` | `verify_glyph_width` (`src/utils.py:151-153`) | Glyphs found with widths outside the expected set |
| `RuntimeError` | `split_font` (`split.py:88-90`) | External tool missing (`cn-font-split` not on PATH) |
| `subprocess.CalledProcessError` | re-raised after logging stderr (`split.py:134-136`) | External tool failed |

Do not define custom exception classes for this project unless the task asks.

---

## Error Handling Patterns

### Pattern 1: Early validation in CLI (fail before any work)

Check every input up front, then start building (`build.py:152-174`):

```python
for style in styles:
    if style not in valid_styles:
        print(f"Error: Invalid style '{style}'. Valid styles: {valid_styles}")
        sys.exit(1)
```

### Pattern 2: Library raises; CLI decides severity

`verify_glyph_width` raises `ValueError`. In the main build path the caller
treats width violations as fatal-worthy but currently prints a warning and
continues (`build.py:82-89`):

```python
try:
    verify_glyph_width(...)
except ValueError as e:
    print(f"  Warning: {e}")
```

Keep this split: raise in the library, catch and classify at the call site.

### Pattern 3: Log context, then re-raise

Never swallow an exception silently. Attach the missing context first:

```python
except subprocess.CalledProcessError as e:
    logger.error(f"Failed to split {font_name}: {e.stderr}")
    raise                                    # split.py:134-136
```

### Pattern 4: Parallel workers fail loudly

With `ProcessPoolExecutor`, each future's exception is printed per style and
then re-raised to abort the whole build (`build.py:211-217`):

```python
for future in as_completed(futures):
    try:
        future.result()
    except Exception as e:
        print(f"Error building {style}: {e}")
        raise
```

### Pattern 5: Top-level catch-all for clean CLI exit

```python
try:
    split_all_fonts(args.input_dir, args.output_dir, config)
except Exception as e:
    print(f"Error splitting fonts: {e}")
    sys.exit(1)                              # split.py:229-234
```

---

## CI Script Errors

`scripts/check_upstream.py` runs inside GitHub Actions, so it writes errors to
**stderr** and exits 1 (`scripts/check_upstream.py:51-55`). This is the newer
convention for scripts under `scripts/`; follow it for new CI-side scripts:

```python
print(f"Error: GitHub API request failed: {e.code} {e.reason}", file=sys.stderr)
sys.exit(1)
```

---

## API Error Responses

Not applicable. This project has no HTTP server. The only network calls are
GitHub REST reads in `scripts/check_upstream.py`.

---

## Common Mistakes

- Calling `sys.exit` from `src/` modules — library code must raise instead.
- Catching an exception and continuing without at least printing what was
  skipped and why.
- Treating glyph-width verification failures as invisible: they mean the 2:1
  ratio contract is broken. If you widen the accepted-width list, change the
  `expected_widths` argument at the caller, not the check itself.
