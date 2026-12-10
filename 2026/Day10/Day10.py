# Advent of Code 2026, Day 10: Icy Expanse
import heapq
import math
from collections import deque
from itertools import combinations
from aocd import get_data

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))     # Up, down, left, right


def parse_regions(text: str) -> list[list[str]]:
    """Split the puzzle input on blank lines into region grids."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    regions: list[list[str]] = []
    current: list[str] = []

    for line in normalized.split("\n"):
        stripped = line.strip()
        if not stripped:
            if current:
                regions.append(current)
                current = []
            continue
        current.append(stripped)

    if current:
        regions.append(current)

    for grid in regions:
        width = len(grid[0])
        if any(len(row) != width for row in grid):
            raise ValueError("Region grid has inconsistent row widths")

    return regions


def robot_mazes(grid: list[str]):
    """Give each robot its own maze: (step table, shelter cells, start cell),
    with that maze's cells numbered 0, 1, 2, ... (the robot starts on 0).

    step[d][cell] is where a robot on `cell` ends up after instruction d
    (itself, if a crystal or the edge is in the way). Each robot's area is
    walled off from the others, so robots never block each other."""
    height, width = len(grid), len(grid[0])
    robots = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"]
    claimed: set[tuple[int, int]] = set()
    mazes = []
    for start in robots:
        # Flood-fill this robot's area, numbering its cells as we go.
        cells, index = [start], {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            for dr, dc in DIRS:
                n = (r + dr, c + dc)
                if 0 <= n[0] < height and 0 <= n[1] < width and grid[n[0]][n[1]] != "#" and n not in index:
                    index[n] = len(cells)
                    cells.append(n)
                    queue.append(n)
        if claimed & index.keys():
            raise ValueError("Two robots share an area; this solution assumes they don't")
        claimed |= index.keys()
        step = [[index.get((r + dr, c + dc), k) for k, (r, c) in enumerate(cells)] for dr, dc in DIRS]
        shelters = {k for k, (r, c) in enumerate(cells) if grid[r][c] == "S"}
        if not shelters:
            raise ValueError(f"Robot at {start} can't reach any shelter")
        mazes.append((step, shelters, 0))
    return mazes


# ---------- Part 1: robots move one at a time ----------

def individual_moves(grid: list[str]) -> int:
    """Each robot walks to the nearest shelter in its own area; add the walks up."""
    total = 0
    for step, shelters, start in robot_mazes(grid):
        dist = {start: 0}
        queue = deque([start])
        while queue:
            cell = queue.popleft()
            if cell in shelters:              # BFS: first shelter reached is nearest
                total += dist[cell]
                break
            for d in range(4):
                nxt = step[d][cell]
                if nxt not in dist:
                    dist[nxt] = dist[cell] + 1
                    queue.append(nxt)
    return total


# ---------- Part 2: every instruction goes to every robot ----------

def pair_distances(maze_a, maze_b):
    """Exact fewest broadcasts to get BOTH robots into shelters, from every pair
    of positions. Found by searching backward from all-in-shelter pairs."""
    step_a, goal_a, _ = maze_a
    step_b, goal_b, _ = maze_b

    def predecessors(step):
        # pred[d][cell] = every cell that instruction d moves onto `cell`
        pred = [[[] for _ in row] for row in step]
        for d, row in enumerate(step):
            for src, dst in enumerate(row):
                pred[d][dst].append(src)
        return pred

    pa, pb = predecessors(step_a), predecessors(step_b)
    nb = len(step_b[0])
    dist = [-1] * (len(step_a[0]) * nb)      # dist[a * nb + b]; -1 = can't finish
    queue = deque()
    for a in goal_a:
        for b in goal_b:
            dist[a * nb + b] = 0
            queue.append((a, b))
    while queue:
        a, b = queue.popleft()
        nd = dist[a * nb + b] + 1
        for d in range(4):
            for x in pa[d][a]:
                for y in pb[d][b]:
                    if dist[x * nb + y] < 0:
                        dist[x * nb + y] = nd
                        queue.append((x, y))
    return dist, nb


def broadcast_moves(grid: list[str]) -> int:
    """Fewest broadcast instructions to have every robot in a shelter at once.

    A* search over all robots' positions together. The estimate of the
    instructions still needed is the hardest PAIR of robots, whose exact
    answer is precomputed. It never overestimates (every robot must still
    finish alongside each partner), so the first finish found is the fewest.
    """
    mazes = robot_mazes(grid)
    k = len(mazes)
    if k == 0:
        return 0
    steps = [m[0] for m in mazes]
    goals = [m[1] for m in mazes]
    start = tuple(m[2] for m in mazes)

    # With one robot, pair it with itself: that's its exact distance.
    pair_list = list(combinations(range(k), 2)) if k > 1 else [(0, 0)]
    pairs = [(i, j, *pair_distances(mazes[i], mazes[j])) for i, j in pair_list]

    def estimate(state):
        worst = 0
        for i, j, dist, nb in pairs:
            d = dist[state[i] * nb + state[j]]
            if d < 0:
                return None                  # This pair can never finish together
            worst = max(worst, d)
        return worst

    h0 = estimate(start)
    if h0 is None:
        raise ValueError("No broadcast sequence puts every robot in a shelter")
    best = {start: 0}
    heap = [(h0, 0, start)]
    while heap:
        _, g, state = heapq.heappop(heap)
        if g > best[state]:
            continue                         # Already reached more cheaply
        if all(state[i] in goals[i] for i in range(k)):
            return g
        for d in range(4):
            nxt = tuple(steps[i][d][state[i]] for i in range(k))
            if g + 1 < best.get(nxt, math.inf):
                h = estimate(nxt)
                if h is None:
                    continue
                best[nxt] = g + 1
                heapq.heappush(heap, (g + 1 + h, g + 1, nxt))
    raise ValueError("No broadcast sequence puts every robot in a shelter")


regions = parse_regions(get_data(day=10, year=2026))

print(f"Part 1: {math.prod(individual_moves(g) for g in regions)}")
print(f"Part 2: {math.prod(broadcast_moves(g) for g in regions)}")
