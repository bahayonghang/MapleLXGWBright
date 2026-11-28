# MapleBright

[English](README.md) | [中文](README_zh.md)

Maple Mono NF + LXGW Bright GB = 2:1 中英文等宽字体

基于 [lvbibir/JetBrainsLxgwNerdMono](https://github.com/lvbibir/JetBrainsLxgwNerdMono) 的合并流水线，源字体和字体族名改为 MapleBright。

## 特性

- 英文字符来自 Maple Mono NF
- 中日韩 (CJK) 字符来自 LXGW Bright GB（Regular / Medium / Italic / Medium Italic）
- 保留 NerdFont 图标并缩放至与中文等宽
  - Powerline 符号 (U+E0A0-U+E0DF) 保持原始垂直边界, 确保终端中正确对齐
  - 普通图标缩放 1.4 倍并垂直居中
- 进度条斜方块 `▰▱` (U+25B0/U+25B1) 按单格宽度绘制, 用于终端状态栏 (`config.yaml` 中的 `bar_glyphs`)
- 完美 2:1 宽度比例 (中文 1200, 英文 600 FUnit)
- 默认字重: Regular, Medium, Italic, MediumItalic
- 可选 Bold / BoldItalic（中文回退到 Medium）
- 支持 YAML 配置文件, 可通过命令行覆盖
- 支持多字重中文字体映射

## 下载

### 快速选择

| 使用场景 | 下载文件 |
|---------|---------|
| 💻 **本地安装** (编辑器/IDE/终端) | `MapleBright.zip` |
| 🌐 **网页使用** (Web Fonts) | `MapleBright-split-woff2.zip` |
| 📄 **只需单个字重** | 选择对应的 `.ttf` 单文件 |

### 文件说明

#### `MapleBright.zip`
> **推荐大多数用户下载**

包含默认 TTF 字体文件, 适用于:
- VSCode / JetBrains IDE / Sublime Text 等编辑器
- Windows Terminal / iTerm2 / Alacritty 等终端
- 系统全局安装

包含字重: Regular, Medium, Italic, MediumItalic

#### `MapleBright-split-woff2.zip`
> **Web 开发者专用**

经过 [cn-font-split](https://github.com/KonghaYao/cn-font-split) 分包优化的 WOFF2 格式, 适用于:
- 网站/博客的 `@font-face` 引用
- 需要按需加载中文字符子集的场景
- 追求极致加载性能的 Web 项目

包含 `all.css` 可直接引用全部字重

#### 单字体文件 (`.ttf`)

如果你只需要特定字重, 可直接下载对应文件:

| 文件名 | 字重 | 适用场景 |
|-------|------|---------|
| `MapleBright-Regular.ttf` | 常规 | 日常编码 (推荐) |
| `MapleBright-Medium.ttf` | 中等 | 偏好稍粗字体 |
| `MapleBright-Italic.ttf` | 斜体 | 注释/变量 |
| `MapleBright-MediumItalic.ttf` | 中等斜体 | - |

## 快速开始

### 使用 uv (推荐)

```bash
# 安装依赖
uv sync

# 构建默认字重
uv run python build.py

# 字体分包 (Web 字体)
# 默认读取 output/fonts 目录下的字体, 并输出到 output/split 目录
uv run python split.py
```

### 使用 Docker

```bash
# 构建镜像
docker build -t maplebright .

# 运行构建
docker run --rm \
    -v $(pwd)/fonts:/app/fonts \
    -v $(pwd)/output:/app/output \
    maplebright

# 构建指定字重
docker run --rm \
    -v $(pwd)/fonts:/app/fonts \
    -v $(pwd)/output:/app/output \
    maplebright --styles Regular,Medium
```

## 源字体

请将以下字体文件放置在 `fonts/` 目录:

### Maple Mono NF

从 [maple-font 发布页面](https://github.com/subframe7536/maple-font/releases) 下载 `MapleMono-NF.zip`，解压后放置以下文件:

- `MapleMono-NF-Regular.ttf`
- `MapleMono-NF-Medium.ttf`
- `MapleMono-NF-Italic.ttf`
- `MapleMono-NF-MediumItalic.ttf`

可选 Bold 字重还需要:

- `MapleMono-NF-Bold.ttf`
- `MapleMono-NF-BoldItalic.ttf`

### LXGW Bright GB

从 [LxgwBright-Code 发布页面](https://github.com/lxgw/LxgwBright-Code/releases) 下载 `LxgwBrightCodeGB.7z`，解压后放置以下文件:

- `LXGWBrightGB-Regular.ttf`
- `LXGWBrightGB-Medium.ttf`
- `LXGWBrightGB-Italic.ttf`
- `LXGWBrightGB-MediumItalic.ttf`

## 输出

- 生成的字体文件保存在 `output/fonts/` 目录。
- 分包后的 Web 字体保存在 `output/split/` 目录。

## 字体分包 (Web 字体)

项目包含一个 `split.py` 脚本, 使用 [cn-font-split](https://github.com/KonghaYao/cn-font-split) 将字体分割为 woff2 子集, 用于 Web 分发:

```bash
# 安装 cn-font-split (需要 Node.js)
npm install -g cn-font-split

# 运行分包脚本 (自动处理 output/fonts 下的所有字体)
uv run python split.py

# 自定义目录
uv run python split.py --input-dir my_fonts --output-dir my_split_fonts
```

输出结构:

```
output/split/
├── all.css                  # 合并所有字体的 CSS 引用
├── MapleBright-Regular/
│   ├── result.css           # 单个字体的 CSS
│   ├── index.html           # 测试页面 (包含分包验证报告)
│   └── *.woff2              # 字体子集
└── ...
```

分包完成后，您可以直接打开 `output/split/<FontName>/index.html` 查看该字体的分包验证报告和预览效果。

> **注意**: 由于浏览器跨域安全策略 (CORS)，直接双击打开 `index.html` 可能无法正常加载字体文件或 JSON 报告。请使用本地 HTTP 服务器查看:
>
> ```bash
> uv run python -m http.server 8000
> # 访问 http://localhost:8000/output/split/<FontName>/index.html
> ```

## 2:1 比例验证

验证中英文字符的完美 2:1 宽度比例:

```bash
# 启动本地 HTTP 服务器打开验证页面
uv run python -m http.server 8000
# 然后访问 http://localhost:8000/verify-2-1.html
```

验证页面现已支持通过下拉菜单切换不同的字重。

对于分包后的 Web 字体，请访问 `http://localhost:8000/verify-2-1-split.html` 进行验证。

或者构建字体后直接在浏览器中打开 `verify-2-1.html`。

![2:1 比例验证](resources/2-1.png)

竖线 (`|`) 应该在所有行之间完美对齐,展示每个中文字符的宽度恰好是英文字符的两倍。

## 命令行选项

### 构建脚本 (build.py)

```
用法: build.py [-h] [--config CONFIG] [--styles STYLES] [--fonts-dir FONTS_DIR]
                [--output-dir OUTPUT_DIR] [--parallel PARALLEL]

选项:
  --config CONFIG         配置文件路径 (默认: config.yaml)
  --styles STYLES         逗号分隔的字重列表 (默认: 从配置文件读取)
  --fonts-dir FONTS_DIR   源字体目录 (默认: fonts/)
  --output-dir OUTPUT_DIR 输出目录 (默认: output/fonts/)
  --parallel PARALLEL     并行工作进程数 (默认: 1)
```

配置优先级: 命令行参数 > config.yaml > 默认值

## 配置文件

`config.yaml` 文件提供集中式的构建配置:

```yaml
# 字体元数据
font:
  family_name: "MapleBright"
  version: "1.0"
  author: "bahayonghang"
  copyright: "Copyright (c) 2024 bahayonghang"
  description: "Maple Mono NF + LXGW Bright GB merged font with 2:1 CJK ratio."
  url: "https://github.com/bahayonghang/MapleLXGWBright"
  license: "This font is licensed under the SIL Open Font License, Version 1.1."
  license_url: "https://openfontlicense.org"

# 源字体目录
fonts_dir: "fonts"

# 字重配置
styles:
  Regular:
    en_font: "MapleMono-NF-Regular.ttf"
    cn_font: "LXGWBrightGB-Regular.ttf"
    display_name: "Regular"
  # ... 其他字重

# 构建选项
build:
  styles: "Regular,Medium,Italic,MediumItalic"
  output_dir: "output/fonts"
  parallel: 1

# 字形宽度配置 (2:1 比例)
width:
  en_width: 600
  cn_width: 1200
  # CJK 视觉缩放因子 (1.0 = 无缩放, 1.02 = 放大 2%)
  visual_scale: 1.02
```

### 多字重中文字体示例

如果中文字体有多个字重, 为每个样式指定不同的 `cn_font`:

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
    cn_font: "LXGWBrightGB-Medium.ttf"  # 回退到 Medium
    display_name: "Bold"
```

### 分包脚本 (split.py)

```
用法: split.py [-h] [--input-dir INPUT_DIR] [--output-dir OUTPUT_DIR]

选项:
  --input-dir INPUT_DIR   包含字体文件的输入目录 (默认: output/fonts)
  --output-dir OUTPUT_DIR 分包字体的输出目录 (默认: output/split)
```

## 项目结构

```
.
├── fonts/                  # 源字体
├── output/                 # 输出目录
│   ├── fonts/              # 生成的 TTF 字体
│   │   └── fonts-manifest.json  # 字体元数据(用于验证页面)
│   └── split/              # 生成的 Web 字体 (WOFF2)
├── src/
│   ├── __init__.py
│   ├── config.py           # 字体配置
│   ├── merge.py            # 核心合并逻辑
│   └── utils.py            # 工具函数
├── build.py                # 主构建脚本
├── split.py                # 字体分包脚本
├── config.yaml             # 构建配置
├── pyproject.toml          # Python 项目配置
├── Dockerfile              # Docker 构建
└── README.md
```

## 致谢

- [lvbibir/JetBrainsLxgwNerdMono](https://github.com/lvbibir/JetBrainsLxgwNerdMono): 本仓库合并流水线的上游
- [maple-font](https://github.com/subframe7536/maple-font): 英文字源与实现参考
- [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts): 提供了丰富的开发者图标
- [LXGW Bright](https://github.com/lxgw/LxgwBright-Code): 中文字源
- [cn-font-split](https://github.com/KonghaYao/cn-font-split): 强大的 Web 字体分包工具

## 许可证

本项目仅供个人使用。请查看源字体的许可证:

- Maple Mono: OFL-1.1
- LXGW Bright: OFL-1.1
- Nerd Fonts: MIT
