"""Font configuration for JetBrainsLxgwNerdMono."""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class FontConfig:
    """Configuration for font building."""

    # Font naming
    family_name: str = "MapleBright"
    family_name_compact: str = "MapleBright"
    version: str = "1.0"

    # CJK visual scale factor (1.0 = no extra scaling, 1.02 = 2% larger)
    visual_scale: float = 1.02

    # Glyph width configuration (2:1 ratio)
    en_width: int = 600  # English character width
    cn_width: int = 1200  # CJK character width (2x)

    # Progress-bar parallelograms U+25B0/U+25B1. Neither source font ships them, so terminals
    # fall back to a font whose shape is ~280 units tall; these fill the cell like agybar's bar.
    bar_glyphs: bool = True
    bar_bottom: int = 0  # baseline-aligned like the reference rendering
    bar_top: int = 480  # ~65% of digit height; one cell cannot hold a taller block without looking narrow
    bar_slant: int = 100  # horizontal lean; 0.21 of height matches the reference shape
    bar_margin: int = 8  # inset from each cell edge so neighbors keep a slanted gap
    bar_stroke: int = 0  # hollow outline thickness; 0 = match the style's U+007C stem

    # CJK Unicode ranges
    cjk_ranges: Tuple[Tuple[int, int], ...] = (
        (0x4E00, 0x9FFF),  # CJK Unified Ideographs
        (0x3400, 0x4DBF),  # CJK Unified Ideographs Extension A
        (0x20000, 0x2A6DF),  # CJK Unified Ideographs Extension B
        (0x2A700, 0x2B73F),  # CJK Unified Ideographs Extension C
        (0x2B740, 0x2B81F),  # CJK Unified Ideographs Extension D
        (0x2B820, 0x2CEAF),  # CJK Unified Ideographs Extension E
        (0x2CEB0, 0x2EBEF),  # CJK Unified Ideographs Extension F
        (0x30000, 0x3134F),  # CJK Unified Ideographs Extension G
        (0x3000, 0x303F),  # CJK Symbols and Punctuation
        (0xFF00, 0xFFEF),  # Halfwidth and Fullwidth Forms
        (0x2E80, 0x2EFF),  # CJK Radicals Supplement
        (0x2F00, 0x2FDF),  # Kangxi Radicals
        (0x3100, 0x312F),  # Bopomofo
        (0x31A0, 0x31BF),  # Bopomofo Extended
        (0x31C0, 0x31EF),  # CJK Strokes
        (0x3200, 0x32FF),  # Enclosed CJK Letters and Months
        (0x3300, 0x33FF),  # CJK Compatibility
        (0xFE30, 0xFE4F),  # CJK Compatibility Forms
    )
