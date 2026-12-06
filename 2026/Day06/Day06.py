# Advent of Code 2026, Day 6: Obscured Airfield
import math
from collections import defaultdict, deque
from aocd import get_data


def parse_wires(text: str) -> dict[str, set[str]]:
    """Undirected adjacency: each light ID -> the IDs it's wired to."""
    graph: dict[str, set[str]] = defaultdict(set)
    for line in text.strip().splitlines():
        light, others = line.split("-")
        for other in others.split(","):
            graph[light].add(other)
            graph[other].add(light)          # Wires work both ways
    return graph


def distances_from(graph: dict[str, set[str]], start: str) -> dict[str, int]:
    """BFS steps from start to every light. In a grid, that's Manhattan distance."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for nxt in graph[light]:
            if nxt not in dist:
                dist[nxt] = dist[light] + 1
                queue.append(nxt)
    return dist


def grid_coordinates(graph: dict[str, set[str]]) -> tuple[dict[str, tuple[int, int]], int]:
    """Give every light a (row, col) in one consistent layout, plus the side length.

    Corners are the only lights with 2 wires. Put corner A at (0, 0) and a
    neighbouring corner B at (0, n-1). A light at (r, c) is r + c steps from A
    and r + (n-1-c) steps from B, which solves to r and c.
    """
    n = math.isqrt(len(graph))
    if n * n != len(graph):
        raise ValueError(f"{len(graph)} lights don't form a square grid")
    corners = [light for light, wires in graph.items() if len(wires) == 2]
    a = corners[0]
    from_a = distances_from(graph, a)
    b = next(c for c in corners if from_a[c] == n - 1)   # A corner on the same edge
    from_b = distances_from(graph, b)
    coords = {}
    for light in graph:
        da, db = from_a[light], from_b[light]
        coords[light] = ((da + db - (n - 1)) // 2, (da - db + (n - 1)) // 2)
    return coords, n


# The 8 ways to rotate or flip a grid, as (x, y) -> new (x, y)
SYMMETRIES = [
    lambda x, y: (x, y), lambda x, y: (-y, x), lambda x, y: (-x, -y), lambda x, y: (y, -x),
    lambda x, y: (-x, y), lambda x, y: (y, x), lambda x, y: (x, -y), lambda x, y: (-y, -x),
]


def placement(coords, anchors):
    """Find the rotation/flip plus shift that puts every anchor light at its target.
    Returns a function from a light ID to its final (x, y)."""
    first, (tx, ty) = next(iter(anchors.items()))
    matches = []
    for turn in SYMMETRIES:
        fx, fy = turn(*coords[first])
        shift = (tx - fx, ty - fy)          # Lines the first anchor up exactly

        def place(light, turn=turn, shift=shift):
            x, y = turn(*coords[light])
            return x + shift[0], y + shift[1]

        if all(place(light) == target for light, target in anchors.items()):
            matches.append(place)
    if len(matches) != 1:
        raise ValueError(f"Expected one orientation, found {len(matches)}")
    return matches[0]


graph = parse_wires(get_data(day=6, year=2026))
coords, n = grid_coordinates(graph)

# Part 1: the light at the middle of the layout
middle = ((n - 1) // 2, (n - 1) // 2)
centre = next(light for light, pos in coords.items() if pos == middle)
print(f"Part 1: {centre}")

# Part 2: orient the layout using the three anchor lights
place = placement(coords, {"1": (47, 30), "2": (29, 59), "3": (56, 35)})
x, y = place("2026")
print(f"Part 2: {x},{y}")
