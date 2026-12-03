"""Polish docs/map.svg into assets/world_map.svg (overhaul phase 9).

A build tool, not part of the game: main.py never imports it. Run it once
after changing the map:

    py -3.10 tools/polish_map.py

It reads the three country polygons from docs/map.svg (never edited),
adds two neutral neighbors that share Libra's west and east borders
(narrow strips at the map's edges, so the world feels bigger without
taking much of the map), gives every border a jagged, natural look, and adds lakes, cities, neutral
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

WIDTH = 1920
HEIGHT = 1080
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

# Neutral neighbors (fictional), built by neutral_lands from Libra's own
# border points so the shared borders match: name, label position, and
# the extra outline points beyond the shared border.
PELLUCIA_COAST = [(-20, 720), (-20, 130), (240, 105)]
VESK_COAST = [(1990, 900), (1990, 170), (1760, 150)]
NEUTRAL_LABELS = [["PELLUCIA", (150, 430)], ["VESK", (1790, 600)]]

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


def neutral_lands(polygons):
    """Build Pellucia (west) and Vesk (east), bordering Libra.

    Libra's points 24 and 0-6 are its west side and 15-18 its east side.
    Pellucia also borders Tokorovka's north coast (its last point to
    Libra's point 6), and Vesk Khamere's north coast (its points 0-1).
    """
    shapes = {}
    for kind, points in polygons:
        shapes[kind] = points
    libra = shapes["home"]
    red = shapes["enemy"]
    green = shapes["friendly"]
    pellucia = ([libra[24]] + libra[0:7] + [red[-1]] + PELLUCIA_COAST)
    vesk = ([libra[18], libra[17], libra[16], libra[15], green[1]]
            + VESK_COAST)
    return [("neutral", pellucia), ("neutral", vesk)]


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
    top = 24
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
    polygons = read_polygons(SOURCE)
    polygons = neutral_lands(polygons) + polygons
    counts = shared_edges(polygons)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '
             + str(WIDTH) + ' ' + str(HEIGHT) + '" font-family="' + FONT
             + '" role="img" aria-label="Map of the Libra Federated States, '
             + 'the Union of Tokorovka, and the Union of Khamere">',
             '<rect width="' + str(WIDTH) + '" height="' + str(HEIGHT)
             + '" fill="' + OCEAN + '"/>']
    for kind, points in polygons:
        fill, stroke = LAND_STYLES[kind]
        parts.append(polygon(jagged_outline(points, counts), fill, stroke, 4))
    for center, radius, seed in LAKES:
        parts.append(polygon(blob(center, radius, seed), OCEAN, "#7d97ab", 3))
    for name, position in NEUTRAL_LABELS:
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
