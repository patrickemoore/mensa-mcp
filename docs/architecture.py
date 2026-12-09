"""Draw docs/architecture.svg by hand: fixed positions, no auto-layout.

Run ``uv run python docs/architecture.py`` after changing a node or label. Icons come from
docs/icons (the generic ones are from the MIT-licensed ``diagrams`` package; the Python logo
is used as the Python Software Foundation's trademark policy allows) and are inlined as data
URIs, so the SVG is self-contained. Everything sits on a white card so it reads the same in
GitHub's light and dark themes.
"""

import base64
from pathlib import Path

HERE = Path(__file__).parent
WIDTH, HEIGHT, ICON = 790, 380, 64
INK, MUTED, LINE = "#1f2328", "#59636e", "#8c959f"
FONT = "font-family='-apple-system, Segoe UI, Helvetica, Arial, sans-serif'"
SMALL = f"font-size='12' fill='{MUTED}'"
TITLE = f"font-size='15' font-weight='600' fill='{INK}'"

# icon, centre x, centre y, label, sub-label
NODES = [
    ("client", 100, 140, "MCP client", "Claude, ChatGPT, ..."),
    ("python", 380, 140, "mensa-mcp", "Python, FastMCP"),
    ("cache", 380, 280, "Cache", "in memory, 1 hour"),
    ("web", 700, 70, "food2050", "UZH canteens (ZFV)"),
    ("web", 700, 210, "cookpit", "ETH canteens"),
]


def icon(name: str, cx: int, cy: int) -> str:
    """Return an <image> with the PNG inlined, centred on (cx, cy)."""
    data = base64.b64encode((HERE / "icons" / f"{name}.png").read_bytes()).decode()
    x, y = cx - ICON // 2, cy - ICON // 2
    return (
        f"<image x='{x}' y='{y}' width='{ICON}' height='{ICON}' "
        f"href='data:image/png;base64,{data}'/>"
    )


def text(x: int, y: int, body: str, style: str = SMALL) -> str:
    """Return text centred on x."""
    return f"<text x='{x}' y='{y}' {FONT} {style} text-anchor='middle'>{body}</text>"


def node(spec: tuple[str, int, int, str, str]) -> str:
    """Return the icon, name and sub-label of one node."""
    name, cx, cy, label, sub = spec
    top = cy + ICON // 2
    return icon(name, cx, cy) + text(cx, top + 22, label, TITLE) + text(cx, top + 40, sub)


def path(points: str, *, arrow: bool = True) -> str:
    """Return a polyline, with an arrowhead at its end unless told otherwise."""
    end = " marker-end='url(#head)'" if arrow else ""
    return f"<polyline points='{points}' fill='none' stroke='{LINE}' stroke-width='2'{end}/>"


def edges() -> str:
    """Return the connectors: client to server, the fork to both sources, the cache tree."""
    fork = 530
    return "".join(
        [
            path("144,140 334,140"),
            text(240, 128, "MCP over stdio or HTTP"),
            path(f"424,140 {fork},140", arrow=False),
            path(f"{fork},70 {fork},210", arrow=False),
            path(f"{fork},70 654,70"),
            text(592, 58, "HTML pages"),
            path(f"{fork},210 654,210"),
            text(592, 198, "JSON API"),
            path("380,220 380,246", arrow=False),
        ]
    )


def svg() -> str:
    """Return the whole diagram as an SVG document."""
    head = (
        "<marker id='head' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='8' "
        f"markerHeight='8' orient='auto'><path d='M0,0 L10,5 L0,10 z' fill='{LINE}'/></marker>"
    )
    card = (
        f"<rect x='1' y='1' width='{WIDTH - 2}' height='{HEIGHT - 2}' rx='16' "
        "fill='#ffffff' stroke='#d0d7de'/>"
    )
    body = card + edges() + "".join(node(n) for n in NODES)
    return (
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{WIDTH}' height='{HEIGHT}' "
        f"viewBox='0 0 {WIDTH} {HEIGHT}'><defs>{head}</defs>{body}</svg>\n"
    )


if __name__ == "__main__":
    (HERE / "architecture.svg").write_text(svg(), encoding="utf-8")
