# Repository Guidelines

## Project Overview

Python font pipeline that builds **MapleBright**, a 2:1 CJK monospace font: English glyphs and Nerd Font icons come from Maple Mono NF; CJK glyphs from LXGW Bright GB / WenKai. Each CJK character gets a 1200-unit advance width versus 600 for Latin (`src/config.py` `en_width`/`cn_width`). A secondary pipeline subsets built TTFs into WOFF2 web fonts via the external `cn-font-split` npm tool.

Naming divergence — do not "fix" one to match the other without intent:
- Package name, docstrings, font metadata strings: `jetbrains-lxgw-nerd-mono` / `JetBrainsLxgwNerdMono`.
- Actual output artifacts and font family: `MapleBright-*.ttf`, family `MapleBright` (`src/config.py`).

## Architecture & Data Flow

```
fonts/*.ttf ──> build.py ──> src/merge.py ──> output/fonts/MapleBright-{Style}.ttf
                                │                    │
              merge_fonts → scale_nerd_icons          └─> split.py ──> output/split/ + all.css
              → center_cjk_glyphs → update_font_names
              → verify_glyph_width (warning-only)
```

1. `build.py` iterates styles from `FontConfig.weight_mapping` (`src/config.py`) — each style maps to `(en_source, cn_source, display_name)`. The mapping drives everything; extra TTFs in `fonts/` are unreferenced.
2. `src/merge.py::merge_fonts` deep-copies CJK glyph outlines from the CN font into the EN base (base wins on name collisions), scales coordinates (`upm_scale * 1.02` visual scale), sets 1200-unit advances, patches `cmap`/`hmtx`/`maxp`/`hhea`. Then `scale_nerd_icons` widens PUA icons (×1.4, centered), and `center_cjk_glyphs` recenters CJK outlines in their advances.
3. `src/utils.py::update_font_names` rewrites all name-table IDs; `verify_glyph_width` checks every advance against `[0, 600, 1200]` but callers downgrade failures to printed warnings — a width violation does not fail the build or CI.
4. `split.py` shells out to globally installed `cn-font-split run -i <ttf> -o <dir>`, post-processes generated CSS with `local()` fallbacks, aggregates into `all.css`. Per-file errors are logged and skipped.
5. `scripts/check_upstream.py` compares upstream release tags (`subframe7536/maple-font`, `lxgw/LxgwBright-Code`) against this repo's latest `v{maple}-{lxgw}` tag and emits GitHub Actions `KEY=VALUE` lines (`NEED_BUILD`, `MAPLE_VERSION`, `LXGW_VERSION`, `*_DOWNLOAD_URL`, `RELEASE_TAG`) on stdout. Configured only by env vars (`GH_TOKEN`/`GITHUB_TOKEN`, `GITHUB_REPOSITORY`, `FORCE_BUILD=true`); no CLI flags.

Note: CI downloads `LXGWBrightGB-*.ttf` from `lxgw/LxgwBright-Code`, while README quick-start instructions reference `LXGWWenKaiMonoGBScreen.ttf` from `lxgw/LxgwWenKai-Screen` — two documented input paths for the CN side.

## Key Directories

- `src/` — importable library: `config.py` (FontConfig dataclass, the single behavior knob), `merge.py` (merging engine), `utils.py` (name tables, CJK range check, width verification).
- `scripts/` — `check_upstream.py` (CI version-compare gate).
- `fonts/` — source font TTFs consumed by `build.py` (gitignored elsewhere via `*.ttf`, re-included here).
- `output/` — build artifacts only (`MapleBright-*.ttf`, `fonts.zip`, `split/`); fully gitignored, never commit.
- `resources/` — `2-1.png`, reference screenshot of correct 2:1 alignment, embedded in both READMEs.
- `.github/workflows/auto-build.yml` — the only CI workflow.
- `.trellis/`, `.claude/`, `.codex/`, `.cursor/`, `.agents/` — agent/workflow tooling configs.

## Development Commands

```bash
uv sync                                        # install deps (only runtime dep: fonttools>=4.47.0)
uv run python build.py                         # build all 4 styles -> output/fonts/
uv run python build.py --styles Regular --parallel 4
uv run python split.py                         # web-subset output/fonts -> output/split/ (needs global cn-font-split)
python scripts/check_upstream.py               # upstream version check; env-driven, prints KEY=VALUE lines
uv run python -m http.server 8000              # then visit /verify-2-1.html and /verify-2-1-split.html
```

Docker: image is `python:3.11-slim`; entrypoint is `uv run python build.py --fonts-dir /app/fonts --output-dir /app/output`; mount volumes at `/app/fonts` and `/app/output`.

CLI flags (verified): `build.py` takes `--styles` (default `Regular,Medium,Italic,MediumItalic`), `--fonts-dir` (default `fonts/`), `--output-dir` (default `output/fonts/`), `--parallel` (default 1), deprecated `--cn-font`. `split.py` takes `--input-dir` (default `output/fonts/`), `--output-dir` (default `output/split/`).

## Code Conventions & Common Patterns

- Google-style docstrings (`Args:`/`Returns:`/`Raises:`) on public functions; full type hints including PEP 604 unions (`str | None`) — requires Python ≥3.10.
- CLI pattern: `argparse` with `RawDescriptionHelpFormatter`, `type=Path` args with repo-relative defaults, `if __name__ == "__main__": main()` guards.
- Both root scripts use the `sys.path.insert(0, str(Path(__file__).parent))` hack before `from src... import` instead of package installs.
- Error handling: print `Error: ...` + `sys.exit(1)` for bad CLI input or missing sources; raise `RuntimeError` for missing external tools; `verify_glyph_width` raises `ValueError`, which callers catch and downgrade to `Warning:` prints; batch loops use broad `except Exception` per item, log, continue.
- Logging inconsistency: `split.py` uses the `logging` module; `build.py`, `src/merge.py`, `src/utils.py` use bare `print()`. Match the file you are editing.
- Dependency injection: a `FontConfig` instance is threaded through every function; no globals, no env reads outside `scripts/check_upstream.py`. `TTFont` objects are mutated in place; source fonts are deep-copied, never modified.
- `pathlib.Path` throughout; `mkdir(parents=True, exist_ok=True)`; explicit `encoding="utf-8"` on text IO.
- Tuning constants are hardcoded with rationale comments, not config entries: visual scale `1.02`, icon scale `1.4`, icon y-center `360`.

## Important Files

| File | Purpose |
|---|---|
| `build.py` | Primary entry point: per-style merge → icon widening → CJK centering → rename → width check → save. |
| `split.py` | Web-font subsetting via `cn-font-split`; emits `output/split/<name>/result.css` + `all.css`. |
| `src/config.py` | `FontConfig`: family/version names, `en_width=600`/`cn_width=1200`, CJK Unicode ranges, `weight_mapping` (populated in `__post_init__`). |
| `src/merge.py` | Core merging engine: `merge_fonts`, `scale_nerd_icons`, `center_cjk_glyphs`, CJK cmap discovery helpers. |
| `src/utils.py` | `update_font_names`/`set_font_name` (full name-table rewrite incl. license metadata), `is_cjk_codepoint`, `verify_glyph_width`. |
| `scripts/check_upstream.py` | Upstream release comparison feeding CI's build decision. |
| `.github/workflows/auto-build.yml` | Nightly cron + manual dispatch; conditional build-and-release gated on `NEED_BUILD`. |
| `verify-2-1.html`, `verify-2-1-split.html` | Manual browser pages validating the 2:1 ratio (bars must align across rows). |

## Runtime/Tooling Preferences

- Python ≥3.10 required (`requires-python = ">=3.10"`); uv is the mandated package manager (`uv.lock` committed); CI uses Python 3.12, Docker uses 3.11-slim.
- Sole runtime dependency: `fonttools>=4.47.0`. Build backend: hatchling (wheel packages `src/`).
- No linter, formatter, type-checker, or pre-commit configuration exists; none is enforced in CI.
- `.gitattributes`: Trellis journal files use `merge=union` — append-only, never rewrite existing journal blocks.
- `output/`, `*.ttf` are gitignored (except `fonts/*.ttf`); platform dot-dirs (`.claude/`, `.codex/`, `.cursor/`, `.agents/`) are gitignored too.

## Testing & QA

**No formal test framework**: no test files, no pytest/unittest config, no dev dependency group, no lint/test CI jobs. QA mechanisms that do exist:

1. **Build-time width check (soft)** — `verify_glyph_width` (`src/utils.py:123`) runs after each style inside `build.py` but its `ValueError` is caught and printed as a warning only. Treat width violations as real defects; they will not fail builds.
2. **Upstream check** — `python scripts/check_upstream.py`; exits 1 on API errors or missing expected assets (`MapleMono-NF.zip`, `LXGWBrightCodeGB.7z`).
3. **CI gate** — nightly cron `0 0 * * *` plus `workflow_dispatch` with `force_build`; releases only when upstream versions changed.
4. **Manual visual verification (primary correctness check)** — after building, serve repo root over HTTP and confirm vertical bars align across Latin/CJK/punctuation/icon rows in `verify-2-1.html` (desktop TTFs) and `verify-2-1-split.html` (web fonts; HTTP server required due to CORS). Reference rendering: `resources/2-1.png`.

Documentation rule: `README.md` (English) and `README_zh.md` (Chinese) are section-for-section mirrors — apply any command/version/structure change to both files.

<!-- TRELLIS:START -->
# Trellis Instructions

These instructions are for AI assistants working in this project.

This project is managed by Trellis. The working knowledge you need lives under `.trellis/`:

- `.trellis/workflow.md` — development phases, when to create tasks, skill routing
- `.trellis/spec/` — package- and layer-scoped coding guidelines (read before writing code in a given layer)
- `.trellis/workspace/` — per-developer journals and session traces
- `.trellis/tasks/` — active and archived tasks (PRDs, research, jsonl context)

If a Trellis command is available on your platform (e.g. `/trellis:finish-work`, `/trellis:continue`), prefer it over manual steps. Not every platform exposes every command.

If you're using Codex or another agent-capable tool, additional project-scoped helpers may live in:
- `.agents/skills/` — reusable Trellis skills
- `.codex/agents/` — optional custom subagents

Managed by Trellis. Edits outside this block are preserved; edits inside may be overwritten by a future `trellis update`.

<!-- TRELLIS:END -->
