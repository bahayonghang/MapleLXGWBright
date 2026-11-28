# MapleBright

[English](README.md) | [中文](README_zh.md)

Maple Mono NF + LXGW Bright GB = 2:1 CJK Monospace Font

Forked from [lvbibir/JetBrainsLxgwNerdMono](https://github.com/lvbibir/JetBrainsLxgwNerdMono). This repository keeps the merge pipeline and changes the source fonts and family name.

## Features

- English characters from Maple Mono NF
- CJK characters from LXGW Bright GB (Regular / Medium / Italic / Medium Italic)
- NerdFont icons preserved and scaled to match CJK width
  - Powerline symbols (U+E0A0-U+E0DF) maintain original vertical bounds for proper terminal alignment
  - Regular icons scaled 1.4x and vertically centered
- Progress-bar parallelograms `▰▱` (U+25B0/U+25B1) drawn to fill one cell for terminal status lines (`bar_glyphs` in `config.yaml`)
- Perfect 2:1 width ratio (CJK 1200, English 600 FUnit)
- Default styles: Regular, Medium, Italic, MediumItalic
- Optional Bold / BoldItalic (CJK falls back to Medium)
- YAML configuration support with CLI override
- Multi-weight Chinese font mapping

## Download

### Quick Selection

| Use Case | Download |
|----------|----------|
| 💻 **Local Install** (Editor/IDE/Terminal) | `MapleBright.zip` |
| 🌐 **Web Usage** (Web Fonts) | `MapleBright-split-woff2.zip` |
| 📄 **Single Weight Only** | Choose the corresponding `.ttf` file |

### File Description

#### `MapleBright.zip`
> **Recommended for most users**

Contains the default TTF font files, suitable for:
- VSCode / JetBrains IDE / Sublime Text and other editors
- Windows Terminal / iTerm2 / Alacritty and other terminals
- System-wide installation

Included weights: Regular, Medium, Italic, MediumItalic

#### `MapleBright-split-woff2.zip`
> **For Web developers**

WOFF2 format optimized with [cn-font-split](https://github.com/KonghaYao/cn-font-split), suitable for:
- Website/blog `@font-face` references
- On-demand loading of CJK character subsets
- Web projects requiring optimal loading performance

Includes `all.css` for importing all weights at once

#### Single Font Files (`.ttf`)

If you only need a specific weight, download the corresponding file directly:

| File | Weight | Use Case |
|------|--------|----------|
| `MapleBright-Regular.ttf` | Regular | Daily coding (Recommended) |
| `MapleBright-Medium.ttf` | Medium | Prefer slightly bolder font |
| `MapleBright-Italic.ttf` | Italic | Comments/variables |
| `MapleBright-MediumItalic.ttf` | Medium Italic | - |

## Quick Start

### Using uv (Recommended)

```bash
# Install dependencies
uv sync

# Build default styles
uv run python build.py

# Font Splitting (Web Fonts)
# Default input: output/fonts, output: output/split
uv run python split.py
```

### Using Docker

```bash
# Build image
docker build -t maplebright .

# Run build
docker run --rm \
    -v $(pwd)/fonts:/app/fonts \
    -v $(pwd)/output:/app/output \
    maplebright

# Build specific styles
docker run --rm \
    -v $(pwd)/fonts:/app/fonts \
    -v $(pwd)/output:/app/output \
    maplebright --styles Regular,Medium
```

## Source Fonts

Place the following fonts in the `fonts/` directory:

### Maple Mono NF

Download `MapleMono-NF.zip` from [maple-font releases](https://github.com/subframe7536/maple-font/releases), extract and place these files:

- `MapleMono-NF-Regular.ttf`
- `MapleMono-NF-Medium.ttf`
- `MapleMono-NF-Italic.ttf`
- `MapleMono-NF-MediumItalic.ttf`

Optional Bold styles also need:

- `MapleMono-NF-Bold.ttf`
- `MapleMono-NF-BoldItalic.ttf`

### LXGW Bright GB

Download `LxgwBrightCodeGB.7z` from [LxgwBright-Code releases](https://github.com/lxgw/LxgwBright-Code/releases), extract and place these files:

- `LXGWBrightGB-Regular.ttf`
- `LXGWBrightGB-Medium.ttf`
- `LXGWBrightGB-Italic.ttf`
- `LXGWBrightGB-MediumItalic.ttf`

## Output

- Generated fonts are saved to `output/fonts/`.
- Split web fonts are saved to `output/split/`.

## Font Splitting (Web Fonts)

The project includes a `split.py` script that uses [cn-font-split](https://github.com/KonghaYao/cn-font-split) to split fonts into woff2 subsets for web delivery:

```bash
# Install cn-font-split (requires Node.js)
npm install -g cn-font-split

# Run split script (processes all fonts in output/fonts)
uv run python split.py

# Custom directories
uv run python split.py --input-dir my_fonts --output-dir my_split_fonts
```

Output structure:

```
output/split/
├── all.css                  # Merged CSS importing all fonts
├── MapleBright-Regular/
│   ├── result.css           # Single font CSS
│   ├── index.html           # Test page (contains splitting report)
│   └── *.woff2              # Font subsets
└── ...
```

After splitting, you can open `output/split/<FontName>/index.html` to view the splitting report and preview the font.

> **Note**: Due to browser CORS policies, directly opening `index.html` may fail to load font files or JSON reports. Please use a local HTTP server:
>
> ```bash
> uv run python -m http.server 8000
> # Visit http://localhost:8000/output/split/<FontName>/index.html
> ```

## 2:1 Ratio Verification

To verify the perfect 2:1 width ratio between CJK and English characters:

```bash
# Open verification page in browser
uv run python -m http.server 8000
# Then visit http://localhost:8000/verify-2-1.html
```

The verification page supports switching between different font weights using the dropdown menu.

For split web fonts, please visit `http://localhost:8000/verify-2-1-split.html`.

Or simply open `verify-2-1.html` directly in your browser after building the fonts.

![2:1 Ratio Verification](resources/2-1.png)

The vertical bars (`|`) should align perfectly across all lines, demonstrating that each CJK character occupies exactly twice the width of an English character.

## Command Line Options

### Build Script (build.py)

```
usage: build.py [-h] [--config CONFIG] [--styles STYLES] [--fonts-dir FONTS_DIR]
                [--output-dir OUTPUT_DIR] [--parallel PARALLEL]

options:
  --config CONFIG         Path to config.yaml (default: config.yaml)
  --styles STYLES         Comma-separated styles (default: from config)
  --fonts-dir FONTS_DIR   Source fonts directory (default: fonts/)
  --output-dir OUTPUT_DIR Output directory (default: output/fonts/)
  --parallel PARALLEL     Parallel workers (default: 1)
```

Configuration priority: CLI args > config.yaml > defaults

## Configuration

The `config.yaml` file provides centralized configuration for the build process:

```yaml
# Font metadata
font:
  family_name: "MapleBright"
  version: "1.0"
  author: "bahayonghang"
  copyright: "Copyright (c) 2024 bahayonghang"
  description: "Maple Mono NF + LXGW Bright GB merged font with 2:1 CJK ratio."
  url: "https://github.com/bahayonghang/MapleLXGWBright"
  license: "This font is licensed under the SIL Open Font License, Version 1.1."
  license_url: "https://openfontlicense.org"

# Source fonts directory
fonts_dir: "fonts"

# Styles configuration
styles:
  Regular:
    en_font: "MapleMono-NF-Regular.ttf"
    cn_font: "LXGWBrightGB-Regular.ttf"
    display_name: "Regular"
  # ... other styles

# Build options
build:
  styles: "Regular,Medium,Italic,MediumItalic"
  output_dir: "output/fonts"
  parallel: 1

# Glyph width configuration (2:1 ratio)
width:
  en_width: 600
  cn_width: 1200
  # CJK visual scale factor (1.0 = no extra scaling, 1.02 = 2% larger)
  visual_scale: 1.02
```

### Multi-Weight Chinese Font Example

For Chinese fonts with multiple weights, specify different `cn_font` for each style:

```yaml
styles:
  Regular:
    en_font: "MapleMono-NF-Regular.ttf"
    cn_font: "LXGWBrightGB-Regular.ttf"
    display_name: "Regular"
  Medium:
    en_font: "MapleMono-NF-Medium.ttf"
    cn_font: "LXGWBrightGB-Medium.ttf"
    display_name: "Medium"
  Bold:
    en_font: "MapleMono-NF-Bold.ttf"
    cn_font: "LXGWBrightGB-Medium.ttf"  # Fallback to Medium
    display_name: "Bold"
```

### Split Script (split.py)

```
usage: split.py [-h] [--input-dir INPUT_DIR] [--output-dir OUTPUT_DIR]

options:
  --input-dir INPUT_DIR   Input directory containing font files (default: output/fonts)
  --output-dir OUTPUT_DIR Output directory for split fonts (default: output/split)
```

## Project Structure

```
.
├── fonts/                  # Source fonts
├── output/                 # Output directory
│   ├── fonts/              # Generated TTF fonts
│   │   └── fonts-manifest.json  # Font metadata for verification pages
│   └── split/              # Generated Web fonts (WOFF2)
├── src/
│   ├── __init__.py
│   ├── config.py           # Font configuration
│   ├── merge.py            # Core merge logic
│   └── utils.py            # Utility functions
├── build.py                # Main build script
├── split.py                # Font splitting script
├── config.yaml             # Build configuration
├── pyproject.toml          # Python project config
├── Dockerfile              # Docker build
└── README.md
```

## Acknowledgments

- [lvbibir/JetBrainsLxgwNerdMono](https://github.com/lvbibir/JetBrainsLxgwNerdMono): Merge pipeline this fork is based on
- [maple-font](https://github.com/subframe7536/maple-font): Source English font and implementation reference
- [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts): Developer icons
- [LXGW Bright](https://github.com/lxgw/LxgwBright-Code): Source CJK font
- [cn-font-split](https://github.com/KonghaYao/cn-font-split): Web font splitting tool

## License

This project is for personal use. Please check the licenses of the source fonts:

- Maple Mono: OFL-1.1
- LXGW Bright: OFL-1.1
- Nerd Fonts: MIT
