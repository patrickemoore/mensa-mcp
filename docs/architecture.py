"""Draw docs/architecture.svg and a 2x PNG from docs/architecture.json, on a fixed grid.

Run ``uv run --with cairosvg python docs/architecture.py``. Icons (docs/icons/SOURCES.md) are
inlined, so the SVG makes no outside requests.
"""

import base64
import contextlib
import json
import re
from pathlib import Path
from typing import Any

HERE = Path(__file__).parent
WIDTH, HEIGHT, ICON = 1200, 614, 64
INK, ACCENT, MUTED, GROUP, BORDER = "#1B1F2A", "#2563EB", "#64748B", "#CBD5E1", "#E2E8F0"
FONT = "font-family='Inter, &quot;Segoe UI&quot;, Helvetica, Arial, sans-serif'"
BRAND = {"python": "#3776AB", "googlecloud": "#4285F4"}
COL = {c: 250 + 220 * c for c in range(4)}
ROW = {r: 130 + 170 * r for r in range(3)}
MARKER = "<marker id='{0}' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7'"
MARKER += " orient='auto'><path d='M0,0 L10,5 L0,10 z' fill='#{0}'/></marker>"
LAYOUT = json.loads((HERE / "architecture.json").read_text("utf-8"))


def icon(name: str, x: int, y: int, size: int) -> str:
    """An <image> of docs/icons/<name>.svg, recoloured, centred on (x, y)."""
    svg = (HERE / "icons" / f"{name}.svg").read_text("utf-8").replace("currentColor", INK)
    if name in BRAND:
        svg = re.sub(r"<path ", f"<path fill='{BRAND[name]}' ", svg)
    box = f"x='{x - size // 2}' y='{y - size // 2}' width='{size}' height='{size}'"
    return (
        f"<image {box} href='data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}'/>"
    )


def _text(x: int, y: int, body: str, style: str, anchor: str = "middle") -> str:
    return f"<text x='{x}' y='{y}' {FONT} {style} text-anchor='{anchor}'>{body}</text>"


def node(spec: list[Any]) -> str:
    """A 64 px icon with its label and tech line under it."""
    name, col, row, label, tech = spec
    x, y = COL[col], ROW[row]
    bold, small = f"font-size='14' font-weight='600' fill='{INK}'", f"font-size='12' fill='{MUTED}'"
    return icon(name, x, y, ICON) + _text(x, y + 58, label, bold) + _text(x, y + 76, tech, small)


def group(spec: list[Any]) -> str:
    """A dashed boundary round one column's rows, with its name (and logo) top left."""
    name, logo, col, first, last = spec
    left, top, height = COL[col] - 110, ROW[first] - 76, ROW[last] - ROW[first] + 172
    dash = f"rx='12' fill='none' stroke='{GROUP}' stroke-width='1.5' stroke-dasharray='6 4'"
    box = f"<rect x='{left}' y='{top}' width='220' height='{height}' {dash}/>"
    badge = icon(logo, left + 22, top + 20, 16) if logo else ""
    style = f"font-size='12' font-weight='600' fill='{MUTED}' letter-spacing='0.5'"
    return box + badge + _text(left + (36 if logo else 14), top + 24, name.upper(), style, "start")


def _line(points: list[tuple[int, int]], colour: str, *, head: bool = True) -> str:
    coords = " ".join(f"{x},{y}" for x, y in points)
    end = f" marker-end='url(#{colour[1:]})'" if head else ""
    return f"<polyline points='{coords}' fill='none' stroke='{colour}' stroke-width='2'{end}/>"


def edges() -> str:
    """Client to server, the fork to the three sources, and the budget's Pub/Sub push."""
    fork, stop = COL[2], COL[3] - 42
    parts = [_line([(COL[0] + 42, ROW[1]), (COL[1] - 42, ROW[1])], ACCENT)]
    parts.append(_line([(COL[1] + 42, ROW[1]), (fork, ROW[1])], ACCENT, head=False))
    parts += [_line([(fork, ROW[1]), (fork, ROW[r]), (stop, ROW[r])], ACCENT) for r in (0, 2)]
    parts.append(_line([(fork, ROW[1]), (stop, ROW[1])], ACCENT))
    parts.append(_line([(COL[1], ROW[0] + 86), (COL[1], ROW[1] - 42)], MUTED))
    caption = _text(COL[1] + 10, ROW[0] + 116, "Pub/Sub", f"font-size='12' fill='{MUTED}'", "start")
    return "".join(parts) + caption


def svg() -> str:
    """The whole diagram."""
    size = f"width='{WIDTH - 1}' height='{HEIGHT - 1}'"
    card = f"<rect x='0.5' y='0.5' {size} rx='16' fill='#FFFFFF' stroke='{BORDER}'/>"
    body = "".join(map(group, LAYOUT["groups"])) + edges() + "".join(map(node, LAYOUT["nodes"]))
    head = f"xmlns='http://www.w3.org/2000/svg' width='{WIDTH}' height='{HEIGHT}'"
    defs = f"<defs>{MARKER.format(ACCENT[1:])}{MARKER.format(MUTED[1:])}</defs>"
    return f"<svg {head} viewBox='0 0 {WIDTH} {HEIGHT}'>{defs}{card}{body}</svg>\n"


def main() -> None:
    """Write the SVG, and the 2x PNG when cairosvg is installed."""
    drawing = svg()
    (HERE / "architecture.svg").write_text(drawing, "utf-8")
    with contextlib.suppress(ImportError):
        import cairosvg  # type: ignore[import-not-found,import-untyped,unused-ignore]  # noqa: PLC0415

        png = str(HERE / "architecture.png")
        cairosvg.svg2png(bytestring=drawing.encode(), write_to=png, scale=2)


if __name__ == "__main__":
    main()
