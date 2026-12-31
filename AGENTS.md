<!-- TRELLIS:START -->
# mini-trellis

Use relevant project knowledge before proposing a design, changing behavior or explaining how the project works. When the current context leaves a gap, open the relevant entry in `.trellis/index.md` or use `mini-trellis-session-insight` for project documents and earlier decisions. Check the source's conditions against the current task. Handle ordinary requests directly.

When the user confirms or corrects a project rule, save it once in the document that owns it unless asked not to save. Use `mini-trellis-remember` (`/mini-trellis:remember` in Claude Code and OpenCode) for ordinary knowledge and project descriptions. Use `mini-trellis-update-spec` for durable contracts and their indexes. Keep conditions, source and implementation status together. Update affected descriptions when behavior changes. Keep task-only decisions and progress in the original plan. A journal entry is optional even with an older guide. Record one on request or for a milestone or handoff worth finding by date. Work with no new knowledge needs no research or journal entry.

Use `mini-trellis-plan` to create a mini task (使用 mini 创建任务) or design a plan. Revise an existing plan at its original path. Use `mini-trellis-task` to find a plan, check its status, or carry out authorized work. A request to find or check a task is read-only.

When the user confirms a choice or changes a plan's scope, update the original plan with the decision and its authorization limits. Verify that each affected request can be followed by name or ID to its work, status and acceptance check. If implementation is also requested, save the decision before or with the first implementation edit and continue within the agreed scope.

Managed by mini-trellis. Edits outside this block are preserved.
<!-- TRELLIS:END -->

# Repository Guidelines

## Project Overview

Python font pipeline that builds **MapleBright**, a 2:1 CJK monospace font: English glyphs and Nerd Font icons come from Maple Mono NF; CJK glyphs from LXGW Bright GB. Each CJK character gets a 1200-unit advance width versus 600 for Latin (`config.yaml` `width.en_width`/`width.cn_width`). A secondary pipeline subsets built TTFs into WOFF2 web fonts via the external `cn-font-split` npm tool.

Naming divergence — do not "fix" one to match the other without intent:
- Package name and many source docstrings: `jetbrains-lxgw-nerd-mono` / `JetBrainsLxgwNerdMono` (inherited from the upstream pipeline).
- Actual output artifacts and font family: `MapleBright-*.ttf`, family `MapleBright` (`config.yaml` `font.family_name`).

## Architecture & Data Flow

```
fonts/*.ttf ──> build.py ──> src/merge.py ──> output/fonts/MapleBright-{Style}.ttf
     ▲               │                              │
config.yaml     merge_fonts → scale_nerd_icons      └─> split.py ──> output/split/ + all.css
                → center_cjk_glyphs → update_font_names
                → verify_glyph_width (warning-only)
```

1. `build.py` loads `config.yaml` (CLI args override YAML). Each style maps to `en_font` / `cn_font` / `display_name`. Default build styles are `Regular,Medium,Italic,MediumItalic`. Extra TTFs in `fonts/` stay unreferenced unless listed. After save, `build.py` writes `output/fonts/fonts-manifest.json` for the verification pages.
2. `src/merge.py::merge_fonts` deep-copies CJK glyph outlines from the CN font into the EN base (base wins on name collisions), scales coordinates (`upm_scale * visual_scale`), sets 1200-unit advances, patches **all** Unicode `cmap` subtables (Office reads format=4), `hmtx`/`maxp`/`hhea`, and merges OS/2 Unicode/code-page ranges. Then `scale_nerd_icons` widens PUA icons (×1.4, centered) except Powerline `U+E0A0–U+E0DF` (width only). `center_cjk_glyphs` centers wide CJK outlines and side-aligns paired punctuation.
3. `src/utils.py::update_font_names` rewrites name-table IDs from YAML metadata (English + zh-CN lang IDs); `verify_glyph_width` checks every advance against `[0, 600, 1200]` but callers downgrade failures to printed warnings — a width violation does not fail the build or CI.
4. `split.py` shells out to globally installed `cn-font-split run -i <ttf> -o <dir>`, post-processes generated CSS with `local()` fallbacks, aggregates into `all.css`. Per-file errors are logged and skipped.
5. `scripts/check_upstream.py` compares upstream release tags (`subframe7536/maple-font`, `lxgw/LxgwBright`) against this repo's latest `v{maple}-{lxgw}` tag and emits GitHub Actions `KEY=VALUE` lines (`NEED_BUILD`, `MAPLE_VERSION`, `LXGW_VERSION`, `*_DOWNLOAD_URL`, `RELEASE_TAG`) on stdout. Configured only by env vars (`GH_TOKEN`/`GITHUB_TOKEN`, `GITHUB_REPOSITORY`, `FORCE_BUILD=true`); no CLI flags.

CI downloads `LXGWBrightGB-*.ttf` from `lxgw/LxgwBright` (`LXGWBrightGB.7z`) and fails if any of the four is missing. `lxgw/LxgwBright-Code` ships `LXGWBrightCodeGB-*` without Medium, so it is not a valid source. Bold/BoldItalic exist in `config.yaml` (CJK falls back to Medium) but are not in the default build or CI copy list.

## Key Directories

- `src/` — importable library: `config.py` (`FontConfig` dataclass: names, widths, `visual_scale`, CJK ranges), `merge.py` (merging engine), `utils.py` (name tables, OS/2 merge, CJK range check, width verification).
- `scripts/` — `check_upstream.py` (CI version-compare gate).
- `fonts/` — source font TTFs consumed by `build.py` (gitignored elsewhere via `*.ttf`, re-included here).
- `output/` — build artifacts only (`MapleBright-*.ttf`, `fonts.zip`, `split/`); fully gitignored, never commit.
- `resources/` — `2-1.png`, reference screenshot of correct 2:1 alignment, embedded in both READMEs.
- `.github/workflows/auto-build.yml` — the only CI workflow.
- `.trellis/`, `.claude/`, `.codex/`, `.cursor/`, `.agents/` — agent/workflow tooling configs.

## Development Commands

```bash
uv sync                                        # install deps (fonttools>=4.47.0, pyyaml>=6.0)
uv run python build.py                         # build default styles from config.yaml -> output/fonts/
uv run python build.py --styles Regular --parallel 4
uv run python split.py                         # web-subset output/fonts -> output/split/ (needs global cn-font-split)
python scripts/check_upstream.py               # upstream version check; env-driven, prints KEY=VALUE lines
uv run python -m http.server 8000              # then visit /verify-2-1.html and /verify-2-1-split.html
```

Docker: image is `python:3.11-slim`; entrypoint is `uv run python build.py --fonts-dir /app/fonts --output-dir /app/output`; mount volumes at `/app/fonts` and `/app/output`. Docker image must copy `config.yaml`.

CLI flags (verified): `build.py` takes `--config` (default `config.yaml`), `--styles` (default from YAML `build.styles`), `--fonts-dir`, `--output-dir`, `--parallel` (default from YAML or 1). Priority: CLI > `config.yaml` > code defaults. `split.py` takes `--input-dir` (default `output/fonts/`), `--output-dir` (default `output/split/`).

## Code Conventions & Common Patterns

- Google-style docstrings (`Args:`/`Returns:`/`Raises:`) on public functions; full type hints including PEP 604 unions (`str | None`) — requires Python ≥3.10.
- CLI pattern: `argparse` with `RawDescriptionHelpFormatter`, `type=Path` args with repo-relative defaults, `if __name__ == "__main__": main()` guards.
- Both root scripts use the `sys.path.insert(0, str(Path(__file__).parent))` hack before `from src... import` instead of package installs.
- Error handling: print `Error: ...` + `sys.exit(1)` for bad CLI input or missing sources; raise `RuntimeError` for missing external tools; `verify_glyph_width` raises `ValueError`, which callers catch and downgrade to `Warning:` prints; batch loops use broad `except Exception` per item, log, continue.
- Logging inconsistency: `split.py` uses the `logging` module; `build.py`, `src/merge.py`, `src/utils.py` use bare `print()`. Match the file you are editing.
- Dependency injection: a `FontConfig` instance is threaded through every function; no globals, no env reads outside `scripts/check_upstream.py`. `TTFont` objects are mutated in place; source fonts are deep-copied, never modified.
- `pathlib.Path` throughout; `mkdir(parents=True, exist_ok=True)`; explicit `encoding="utf-8"` on text IO.
- CJK visual scale lives in `config.yaml` `width.visual_scale` (this fork: `1.02`). Icon scale `1.4` and icon y-center `360` stay hardcoded with rationale comments.

## Important Files

| File | Purpose |
|---|---|
| `config.yaml` | Build behavior knob: family metadata, per-style EN/CN files, default styles, widths, `visual_scale`. |
| `build.py` | Primary entry point: load YAML → per-style merge → icon widening → CJK centering → rename → width check → save → write `fonts-manifest.json`. |
| `split.py` | Web-font subsetting via `cn-font-split`; emits `output/split/<name>/result.css` + `all.css`. |
| `src/config.py` | `FontConfig`: family/version names, `visual_scale`, `en_width=600`/`cn_width=1200`, CJK Unicode ranges. Style file mapping lives in `config.yaml`. |
| `src/merge.py` | Core merging engine: `merge_fonts`, `scale_nerd_icons`, `center_cjk_glyphs`, CJK cmap discovery helpers. |
| `src/utils.py` | `update_font_names`/`set_font_name` (name-table rewrite incl. zh-CN IDs), `merge_os2_ranges`, `is_cjk_codepoint`, `verify_glyph_width`. |
| `scripts/check_upstream.py` | Upstream release comparison feeding CI's build decision. |
| `.github/workflows/auto-build.yml` | Nightly cron + manual dispatch; conditional build-and-release gated on `NEED_BUILD`. |
| `verify-2-1.html`, `verify-2-1-split.html` | Manual browser pages validating the 2:1 ratio (bars must align across rows). |

## Runtime/Tooling Preferences

- Python ≥3.10 required (`requires-python = ">=3.10"`); uv is the mandated package manager (`uv.lock` committed); CI uses Python 3.12, Docker uses 3.11-slim.
- Runtime dependencies: `fonttools>=4.47.0`, `pyyaml>=6.0`. Build backend: hatchling (wheel packages `src/`).
- No linter, formatter, type-checker, or pre-commit configuration exists; none is enforced in CI.
- `.gitattributes`: Trellis journal files use `merge=union` — append-only, never rewrite existing journal blocks.
- `output/`, `*.ttf` are gitignored (except `fonts/*.ttf`); platform dot-dirs (`.claude/`, `.codex/`, `.cursor/`, `.agents/`) are gitignored too.

## Testing & QA

**No formal test framework**: no test files, no pytest/unittest config, no dev dependency group, no lint/test CI jobs. QA mechanisms that do exist:

1. **Build-time width check (soft)** — `verify_glyph_width` (`src/utils.py:123`) runs after each style inside `build.py` but its `ValueError` is caught and printed as a warning only. Treat width violations as real defects; they will not fail builds.
2. **Upstream check** — `python scripts/check_upstream.py`; exits 1 on API errors or missing expected assets (`MapleMono-NF.zip`, `LXGWBrightGB.7z`).
3. **CI gate** — nightly cron `0 0 * * *` plus `workflow_dispatch` with `force_build`; releases only when upstream versions changed.
4. **Manual visual verification (primary correctness check)** — after building, serve repo root over HTTP and confirm vertical bars align across Latin/CJK/punctuation/icon rows in `verify-2-1.html` (desktop TTFs) and `verify-2-1-split.html` (web fonts; HTTP server required due to CORS). Reference rendering: `resources/2-1.png`.

Documentation rule: `README.md` (English) and `README_zh.md` (Chinese) are section-for-section mirrors — apply any command/version/structure change to both files.

## Agent skills

### Issue tracker

Issues and specs are tracked in this repo's GitHub Issues via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Uses the five default triage labels (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout (`GLOSSARY.md` and `docs/adr/` at the repo root). See `docs/agents/domain.md`.
