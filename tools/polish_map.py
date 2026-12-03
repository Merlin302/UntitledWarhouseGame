"""Polish docs/map.svg into assets/world_map.svg (overhaul phase 9).

A build tool, not part of the game: main.py never imports it. Run it once
after changing the map:

    py -3.10 tools/polish_map.py

It reads the three country polygons from docs/map.svg (never edited),
extends Tokorovka up Libra's west side and Khamere up its east side (so
the two neighbors border most of Libra and only its north coast faces the
sea), gives every border a jagged, natural look, and adds lakes, cities, neutral
neighbors, labels, and a legend. The jitter uses random.Random seeded from
each border's two end points, so every run gives the same map, and a
border shared by two countries is computed once and reused (reversed if
needed), so the countries meet exactly with no gaps or overlaps.
"""

import math
import os
import random
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "docs", "map.svg")
TARGET = os.path.join(ROOT, "assets", "world_map.svg")

# The canvas: the source's 1920 x 1080 plus a northern sea above it.
LEFT = 0
TOP = -180
WIDTH = 1920
HEIGHT = 1260
FONT = "Segoe UI, Helvetica, Arial, sans-serif"

# Muted fills and strokes that fit THEME_CSS (no neon).
OCEAN = "#d6e2ea"
LAND_STYLES = {
    "home": ["#a9c0d8", "#4f6f91"],
    "enemy": ["#dcaaa4", "#9a514a"],
    "friendly": ["#b3cfa9", "#557d4b"],
    "neutral": ["#d3d1ca", "#8a877e"],
}
# Source classes in docs/map.svg: blue, red, green.
SOURCE_CLASSES = {"cls-1": "home", "cls-2": "enemy", "cls-3": "friendly"}

# Jitter: how far a midpoint may move, as a fraction of the segment.
LAND_ROUGHNESS = 0.12
COAST_ROUGHNESS = 0.18
MAX_OFFSET = 38.0
MIN_SEGMENT = 9.0

# Neutral neighbors (fictional): name, label position, outline.
NEUTRAL_LANDS = [
    ["PELLUCIA", (800, -100),
     [(250, -200), (1350, -200), (1330, -75), (1150, -42), (900, -32),
      (650, -52), (420, -40), (270, -92)]],
    ["VESK", (85, -95),
     [(-20, -200), (170, -200), (205, -110), (150, -30), (-20, -22)]],
]

# Land added to the source's red and green polygons. Each list runs from
# the source polygon's last point toward Libra's border points.
TOKOROVKA_WEST = [(60, 640), (120, 420), (90, 160), (300, 110)]
KHAMERE_EAST = [(1640, 22), (1990, 22), (1990, 1184)]

# Lakes: center, radius, seed.
LAKES = [
    [(1160, 250), 46, 1],
    [(610, 300), 32, 2],
    [(470, 830), 30, 3],
    [(1050, 1010), 28, 4],
]

# Cities: name, position, kind ("capital", "start", "city"), label side.
CITIES = [
    ["Concordia", (1000, 380), "capital", "below"],
    ["Port Aldmouth", (560, 150), "start", "below"],
    ["Ironreach", (800, 612), "start", "above"],
    ["Northhold", (1300, 155), "start", "below"],
    ["Millbrook", (480, 460), "city", "below"],
    ["Easton Yards", (1450, 690), "city", "above"],
    ["Tokorov", (180, 860), "capital", "below"],
    ["Vostrel", (860, 770), "city", "below"],
    ["Zharsk", (220, 400), "city", "below"],
    ["Port Kesh", (1790, 430), "city", "below"],
    ["Khamar", (1560, 1035), "capital", "right"],
]

# Country labels: text, position, size.
COUNTRY_LABELS = [
    ["LIBRA FEDERATED STATES", (980, 530), 60],
    ["UNION OF TOKOROVKA", (620, 955), 52],
    ["UNION OF KHAMERE", (1400, 985), 46],
]

LEGEND_ROWS = [
    ["home", "Libra (you)"],
    ["enemy", "Tokorovka"],
    ["friendly", "Khamere"],
    ["neutral", "Neutral"],
]


def read_polygons(path):
    """Read the source polygons as (kind, [(x, y), ...]) pairs."""
    text = open(path, encoding="latin-1").read()
    polygons = []
    for match in re.finditer(r'points="([^"]+)"\s+class="(cls-\d)"', text):
        points = []
        for pair in match.group(1).split():
            x_text, y_text = pair.split(",")
            points.append((float(x_text), float(y_text)))
        polygons.append((SOURCE_CLASSES[match.group(2)], points))
    return polygons


def extend_neighbors(polygons):
    """Grow Tokorovka (west) and Khamere (east) around Libra.

    The new borders reuse Libra's own points, so they are shared edges.
    Libra's points: 0-5 and 24 are its west side, 15-19 its east side.
    """
    shapes = {}
    for kind, points in polygons:
        shapes[kind] = points
    libra = shapes["home"]
    red = shapes["enemy"]
    green = shapes["friendly"]
    # Red ends at its west coast, then follows Libra's west side south
    # (24, 0, 1, ..., 5) back to its first point, Libra's point 6.
    west_side = [libra[24]] + libra[0:6]
    new_red = red + TOKOROVKA_WEST + west_side
    # Green starts at Libra's point 15; follow Libra's east side north
    # (15-19), then the new coast, then the source's south part.
    new_green = libra[15:20] + KHAMERE_EAST + green[2:]
    return [("home", libra), ("enemy", new_red), ("friendly", new_green)]


def subdivide(start, end, roughness, rng):
    """Midpoint displacement: the points from start up to (not) end."""
    length = math.dist(start, end)
    if length < MIN_SEGMENT:
        return [start]
    mid_x = (start[0] + end[0]) / 2
    mid_y = (start[1] + end[1]) / 2
    normal_x = -(end[1] - start[1]) / length
    normal_y = (end[0] - start[0]) / length
    offset = rng.uniform(-1, 1) * min(length * roughness, MAX_OFFSET)
    mid = (mid_x + normal_x * offset, mid_y + normal_y * offset)
    return (subdivide(start, mid, roughness, rng)
            + subdivide(mid, end, roughness, rng))


def edge_key(start, end):
    """The same key for an edge whichever way it is walked."""
    first = (round(start[0], 2), round(start[1], 2))
    second = (round(end[0], 2), round(end[1], 2))
    return (min(first, second), max(first, second))


def jagged_edge(start, end, roughness):
    """Jitter one edge, identically for both countries that share it."""
    key = edge_key(start, end)
    rng = random.Random(str(key))
    points = subdivide(key[0], key[1], roughness, rng) + [key[1]]
    if (round(start[0], 2), round(start[1], 2)) != key[0]:
        points.reverse()
    return points[:-1]


def shared_edges(polygons):
    """Count how many polygons use each edge."""
    counts = {}
    for kind, points in polygons:
        for index in range(len(points)):
            key = edge_key(points[index], points[(index + 1) % len(points)])
            counts[key] = counts.get(key, 0) + 1
    return counts


def jagged_outline(points, counts):
    """Jitter every edge of a polygon; land borders less than coasts."""
    outline = []
    for index in range(len(points)):
        start = points[index]
        end = points[(index + 1) % len(points)]
        if counts.get(edge_key(start, end), 0) > 1:
            roughness = LAND_ROUGHNESS
        else:
            roughness = COAST_ROUGHNESS
        outline = outline + jagged_edge(start, end, roughness)
    return outline


def blob(center, radius, seed):
    """An irregular closed shape around a center (lakes)."""
    rng = random.Random(seed)
    corners = []
    for step in range(9):
        angle = 2 * math.pi * step / 9
        distance = radius * rng.uniform(0.7, 1.25)
        corners.append((center[0] + math.cos(angle) * distance * 1.4,
                        center[1] + math.sin(angle) * distance))
    outline = []
    for index in range(len(corners)):
        outline = outline + subdivide(corners[index],
                                      corners[(index + 1) % len(corners)],
                                      0.2, rng)
    return outline


def points_text(points):
    """SVG points text with one decimal place."""
    parts = []
    for x, y in points:
        parts.append(str(round(x, 1)) + "," + str(round(y, 1)))
    return " ".join(parts)


def polygon(points, fill, stroke, width):
    """One SVG polygon element."""
    return ('<polygon points="' + points_text(points) + '" fill="' + fill
            + '" stroke="' + stroke + '" stroke-width="' + str(width)
            + '" stroke-linejoin="round"/>')


def label(text, position, size, weight="normal", anchor="middle",
          fill="#2f3b48"):
    """Text with a pale halo so it reads on any color."""
    return ('<text x="' + str(position[0]) + '" y="' + str(position[1])
            + '" font-size="' + str(size) + '" font-weight="' + weight
            + '" text-anchor="' + anchor + '" fill="' + fill
            + '" stroke="#f4f6f8" stroke-width="' + str(round(size / 6))
            + '" paint-order="stroke" stroke-linejoin="round">' + text
            + '</text>')


def star(center, size):
    """A five-pointed star for a capital."""
    points = []
    for step in range(10):
        angle = -math.pi / 2 + math.pi * step / 5
        if step % 2 == 0:
            distance = size
        else:
            distance = size * 0.45
        points.append((center[0] + math.cos(angle) * distance,
                       center[1] + math.sin(angle) * distance))
    return polygon(points, "#2f3b48", "#f4f6f8", 3)


def city(name, position, kind, side):
    """A city marker and its label."""
    parts = []
    if kind == "capital":
        parts.append(star(position, 20))
    elif kind == "start":
        parts.append('<circle cx="' + str(position[0]) + '" cy="'
                     + str(position[1]) + '" r="13" fill="#d08a1e" '
                     + 'stroke="#2f3b48" stroke-width="4"/>')
    else:
        parts.append('<circle cx="' + str(position[0]) + '" cy="'
                     + str(position[1]) + '" r="9" fill="#2f3b48"/>')
    size = 42
    if kind == "city":
        size = 38
    x, y = position
    if side == "right":
        parts.append(label(name, (x + 26, y + 13), size, "600", "start"))
    elif side == "above":
        parts.append(label(name, (x, y - 24), size, "600"))
    else:
        parts.append(label(name, (x, y + 52), size, "600"))
    return "\n".join(parts)


def legend():
    """The color key plus the capital, start, and city markers."""
    left = 1648
    top = TOP + 20
    row_height = 44
    rows = len(LEGEND_ROWS) + 3
    parts = ['<rect x="' + str(left) + '" y="' + str(top) + '" width="256" '
             + 'height="' + str(rows * row_height + 20) + '" rx="14" '
             + 'fill="#f4f6f8" fill-opacity="0.92" stroke="#8a877e" '
             + 'stroke-width="2"/>']
    y = top + 42
    for kind, text in LEGEND_ROWS:
        fill, stroke = LAND_STYLES[kind]
        parts.append('<rect x="' + str(left + 16) + '" y="' + str(y - 26)
                     + '" width="40" height="30" rx="5" fill="' + fill
                     + '" stroke="' + stroke + '" stroke-width="3"/>')
        parts.append(label(text, (left + 68, y), 32, "normal", "start"))
        y = y + row_height
    parts.append(star((left + 36, y - 11), 17))
    parts.append(label("Capital", (left + 68, y), 32, "normal", "start"))
    y = y + row_height
    parts.append('<circle cx="' + str(left + 36) + '" cy="' + str(y - 11)
                 + '" r="12" fill="#d08a1e" stroke="#2f3b48" '
                 + 'stroke-width="4"/>')
    parts.append(label("Start", (left + 68, y), 32, "normal", "start"))
    y = y + row_height
    parts.append('<circle cx="' + str(left + 36) + '" cy="' + str(y - 11)
                 + '" r="9" fill="#2f3b48"/>')
    parts.append(label("City", (left + 68, y), 32, "normal", "start"))
    return "\n".join(parts)


def build_map():
    """Build the whole polished SVG text."""
    polygons = extend_neighbors(read_polygons(SOURCE))
    counts = shared_edges(polygons)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="'
             + str(LEFT) + ' ' + str(TOP) + ' ' + str(WIDTH) + ' '
             + str(HEIGHT) + '" font-family="' + FONT
             + '" role="img" aria-label="Map of the Libra Federated States, '
             + 'the Union of Tokorovka, and the Union of Khamere">',
             '<rect x="' + str(LEFT) + '" y="' + str(TOP) + '" width="'
             + str(WIDTH) + '" height="' + str(HEIGHT)
             + '" fill="' + OCEAN + '"/>']
    for name, position, outline in NEUTRAL_LANDS:
        fill, stroke = LAND_STYLES["neutral"]
        jagged = []
        for index in range(len(outline)):
            rng = random.Random(name + str(index))
            jagged = jagged + subdivide(outline[index],
                                        outline[(index + 1) % len(outline)],
                                        COAST_ROUGHNESS, rng)
        parts.append(polygon(jagged, fill, stroke, 3))
    for kind, points in polygons:
        fill, stroke = LAND_STYLES[kind]
        parts.append(polygon(jagged_outline(points, counts), fill, stroke, 4))
    for center, radius, seed in LAKES:
        parts.append(polygon(blob(center, radius, seed), OCEAN, "#7d97ab", 3))
    for name, position, outline in NEUTRAL_LANDS:
        parts.append(label(name, position, 36, "600", fill="#5b5850"))
    for text, position, size in COUNTRY_LABELS:
        parts.append(label(text, position, size, "700"))
    for name, position, kind, side in CITIES:
        parts.append(city(name, position, kind, side))
    parts.append(legend())
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    """Write assets/world_map.svg and report its size."""
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    text = build_map()
    with open(TARGET, "w", encoding="utf-8") as file:
        file.write(text)
    print("Wrote", TARGET, "(" + str(len(text.encode("utf-8")) // 1024)
          + " KB)")


if __name__ == "__main__":
    main()
