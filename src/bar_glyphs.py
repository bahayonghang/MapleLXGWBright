"""Draw terminal progress-bar parallelograms (U+25B0 / U+25B1) into the merged font."""

import math

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from .config import FontConfig

FILLED_CODEPOINT = 0x25B0
OUTLINE_CODEPOINT = 0x25B1


def _stem_width(font: TTFont) -> int:
    """Return the horizontal stem width of U+007C so outlines match the style weight."""
    cmap = font.getBestCmap()
    glyph_name = cmap.get(ord("|"))
    if glyph_name is None:
        return 80
    glyph_set = font.getGlyphSet()
    bounds_pen = BoundsPen(glyph_set)
    glyph_set[glyph_name].draw(bounds_pen)
    if bounds_pen.bounds is None:
        return 80
    _, y_min, _, y_max = bounds_pen.bounds
    # Italic bars lean, so their bounding box is far wider than the stem; area / height is not.
    area_pen = AreaPen(glyph_set)
    glyph_set[glyph_name].draw(area_pen)
    return max(1, round(abs(area_pen.value) / (y_max - y_min)))


def _draw_parallelogram(config: FontConfig, stroke: int | None):
    """Build a parallelogram glyph spanning one English cell; `stroke` makes it hollow.

    Args:
        config: FontConfig with bar geometry and `en_width`
        stroke: Outline thickness, or None for a filled shape

    Returns:
        TrueType Glyph object
    """
    width = config.en_width
    bottom = config.bar_bottom
    top = config.bar_top
    slant = config.bar_slant
    margin = config.bar_margin
    height = top - bottom

    pen = TTGlyphPen(None)
    # Outer contour runs clockwise (TrueType fill direction).
    outer = [
        (margin, bottom),
        (margin + slant, top),
        (width - margin, top),
        (width - margin - slant, bottom),
    ]
    pen.moveTo(outer[0])
    for point in outer[1:]:
        pen.lineTo(point)
    pen.closePath()

    if stroke is not None:
        # Slanted sides need a wider horizontal inset to keep the perpendicular stroke even.
        h_inset = stroke * math.hypot(1.0, slant / height)

        def left(y: float) -> float:
            return margin + slant * (y - bottom) / height + h_inset

        def right(y: float) -> float:
            return width - margin - slant + slant * (y - bottom) / height - h_inset

        y_lo = bottom + stroke
        y_hi = top - stroke
        inner = [
            (left(y_lo), y_lo),
            (right(y_lo), y_lo),
            (right(y_hi), y_hi),
            (left(y_hi), y_hi),
        ]
        pen.moveTo((round(inner[0][0]), round(inner[0][1])))
        for x, y in inner[1:]:
            pen.lineTo((round(x), round(y)))
        pen.closePath()

    return pen.glyph()


def add_bar_glyphs(font: TTFont, config: FontConfig) -> None:
    """Add or replace U+25B0 / U+25B1 with cell-filling parallelograms.

    The base fonts either lack these glyphs (terminals then fall back to another font with a
    much smaller shape) or draw them too small for a status-line progress bar.

    Args:
        font: TTFont object to modify in place
        config: FontConfig with bar geometry
    """
    if not config.bar_glyphs:
        return

    stroke = config.bar_stroke or _stem_width(font)
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    best_cmap = font.getBestCmap()
    glyph_order = font.getGlyphOrder()
    added: list[str] = []

    for codepoint, glyph_stroke in (
        (FILLED_CODEPOINT, None),
        (OUTLINE_CODEPOINT, stroke),
    ):
        glyph_name = best_cmap.get(codepoint) or f"uni{codepoint:04X}"
        glyph = _draw_parallelogram(config, glyph_stroke)
        glyph.recalcBounds(glyf)
        glyf.glyphs[glyph_name] = glyph
        hmtx.metrics[glyph_name] = (config.en_width, glyph.xMin)
        if glyph_name not in glyph_order:
            added.append(glyph_name)

        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[codepoint] = glyph_name

    if added:
        font.setGlyphOrder(glyph_order + added)
        font["maxp"].numGlyphs = len(glyph_order) + len(added)

    print(f"  Drew bar glyphs U+25B0/U+25B1 (stroke {stroke}, added {len(added)})")
