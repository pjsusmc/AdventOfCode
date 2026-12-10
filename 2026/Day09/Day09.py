# Advent of Code 2026, Day 9: Peaceful Parlor
import sys
from collections import deque
from aocd import get_data

sys.setrecursionlimit(100_000)      # The part 2 search is recursive

# Bit indices for the 6 trace shapes:
# 0: '|', 1: '-', 2: 'F', 3: '7', 4: 'L', 5: 'J'
SHAPES: tuple[str, ...] = ("|", "-", "F", "7", "L", "J")
SHAPE_TO_BIT: dict[str, int] = {s: 1 << i for i, s in enumerate(SHAPES)}
ALL_MASK: int = (1 << len(SHAPES)) - 1

BASE_COST: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

# Direction deltas: (dr, dc) for N, S, E, W
DIR_DELTA: dict[str, tuple[int, int]] = {
    "N": (-1, 0),
    "S": (1, 0),
    "E": (0, 1),
    "W": (0, -1),
}

OPPOSITE: dict[str, str] = {
    "N": "S",
    "S": "N",
    "E": "W",
    "W": "E",
}

# Which directions each shape opens into
SHAPE_DIRS: dict[str, frozenset[str]] = {
    "|": frozenset({"N", "S"}),
    "-": frozenset({"E", "W"}),
    "F": frozenset({"S", "E"}),
    "7": frozenset({"S", "W"}),
    "L": frozenset({"N", "E"}),
    "J": frozenset({"N", "W"}),
}

# Precompute bitmasks:
# DIR_HAS_MASK[d]     -> bitmask of shapes that include direction d
# DIR_LACKS_MASK[d]   -> bitmask of shapes that do NOT include direction d
DIR_HAS_MASK: dict[str, int] = {
    d: sum(SHAPE_TO_BIT[s] for s in SHAPES if d in SHAPE_DIRS[s])
    for d in DIR_DELTA
}
DIR_LACKS_MASK: dict[str, int] = {
    d: ALL_MASK ^ DIR_HAS_MASK[d]
    for d in DIR_DELTA
}

# For each direction d, which neighbor (dr, dc) it points to
NEIGHBOR_STEPS: tuple[tuple[str, int, int], ...] = (
    ("N", -1, 0),
    ("S", 1, 0),
    ("E", 0, 1),
    ("W", 0, -1),
)


def parse_grid(text: str) -> list[str]:
    """Return non-empty rows of the mainboard sketch."""
    rows = [line.strip() for line in text.splitlines() if line.strip()]
    if not rows:
        raise ValueError("Mainboard input is empty")
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("Mainboard rows have inconsistent widths")
    return rows


def initial_masks(grid: list[str]) -> list[list[int]]:
    """Build initial 6-bit shape masks (`0` for obstructions `#`)."""
    masks: list[list[int]] = []
    for row in grid:
        m_row: list[int] = []
        for ch in row:
            if ch == "#":
                m_row.append(0)
            elif ch == ".":
                m_row.append(ALL_MASK)
            elif ch in SHAPE_TO_BIT:
                m_row.append(SHAPE_TO_BIT[ch])
            else:
                raise ValueError(f"Unexpected tile character: {ch!r}")
        masks.append(m_row)
    return masks


def propagate(masks: list[list[int]], queue: deque[tuple[int, int]]) -> bool:
    """Propagate shape constraints from `queue` until fixed point or contradiction."""
    height = len(masks)
    width = len(masks[0])
    in_queue = set(queue)

    while queue:
        r, c = queue.popleft()
        in_queue.discard((r, c))
        cur = masks[r][c]
        if cur == 0:
            return False

        # 1. If a neighbor's allowed shapes ALL require direction `opp`,
        #    then (r, c) MUST include direction `d` (so drop shapes lacking `d`).
        # 2. Any shape at (r, c) that includes direction `d` can only connect if
        #    neighbor in direction `d` is in-bounds and allows `opp`.
        allowed_from_neighbors = ALL_MASK

        for d, dr, dc in NEIGHBOR_STEPS:
            nr, nc = r + dr, c + dc
            opp = OPPOSITE[d]
            if 0 <= nr < height and 0 <= nc < width:
                nb_mask = masks[nr][nc]
                # Neighbor exists: if every candidate shape in neighbor opens `opp`,
                # then (r, c) must open `d`.
                if nb_mask != 0 and (nb_mask & DIR_LACKS_MASK[opp]) == 0:
                    allowed_from_neighbors &= DIR_HAS_MASK[d]
                # If neighbor cannot open `opp` at all, (r, c) cannot open `d`.
                if (nb_mask & DIR_HAS_MASK[opp]) == 0:
                    allowed_from_neighbors &= DIR_LACKS_MASK[d]
            else:
                # Out of bounds: (r, c) cannot open `d`.
                allowed_from_neighbors &= DIR_LACKS_MASK[d]

        nxt = cur & allowed_from_neighbors
        if nxt == 0:
            return False

        if nxt != cur:
            masks[r][c] = nxt
            for _, dr, dc in NEIGHBOR_STEPS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < height and 0 <= nc < width and masks[nr][nc] != 0:
                    if (nr, nc) not in in_queue:
                        queue.append((nr, nc))
                        in_queue.add((nr, nc))

    return True


def score_masks(masks: list[list[int]]) -> int:
    """Sum print time in microseconds for all uniquely resolved trace tiles."""
    total = 0
    for r, row in enumerate(masks):
        for c, m in enumerate(row):
            if m != 0 and (m & (m - 1)) == 0:          # Exactly one shape left
                shape = SHAPES[m.bit_length() - 1]
                total += BASE_COST[shape] * (1 + r + 1000 * c)
    return total


# ===== Part 2: wires between tiles as on/off =====

EDGE_SHAPE_DIRS = {"|": "NS", "-": "EW", "F": "SE", "7": "SW", "L": "NE", "J": "NW"}
DIRS = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}
DIRS_TO_SHAPE = {frozenset(d): s for s, d in EDGE_SHAPE_DIRS.items()}


class Board:
    """Every tile that isn't '#' must have exactly two wires, and all wires
    must form one loop. Edges are pairs of neighbouring tiles; each is
    True (wired), False (not wired) or missing from `state` (undecided)."""

    def __init__(self, rows):
        self.rows = rows
        self.cells = [(r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch != "#"]
        cellset = set(self.cells)
        self.edges_of = {cell: [] for cell in self.cells}
        for r, c in self.cells:
            for dr, dc in DIRS.values():
                n = (r + dr, c + dc)
                if n in cellset:
                    self.edges_of[(r, c)].append(frozenset({(r, c), n}))
        self.state = {}
        self.dirty = set()

    def edge(self, cell, d):
        dr, dc = DIRS[d]
        return frozenset({cell, (cell[0] + dr, cell[1] + dc)})

    def initial(self):
        """Fix the wires of every undamaged tile."""
        for cell in self.cells:
            ch = self.rows[cell[0]][cell[1]]
            if ch in EDGE_SHAPE_DIRS:
                for d in DIRS:
                    e = self.edge(cell, d)
                    want = d in EDGE_SHAPE_DIRS[ch]
                    if e not in self.edges_of[cell]:
                        if want:
                            return False      # Points off the board or into '#'
                        continue
                    if not self.set(e, want):
                        return False
        return True

    def set(self, e, value):
        old = self.state.get(e)
        if old is None:
            self.state[e] = value
            self.dirty.update(e)          # Both tiles on this edge need rechecking
            return True
        return old == value

    def propagate(self):
        """Apply deductions until nothing changes. False means a contradiction."""
        while True:
            # Rule 1: each tile has exactly two wires.
            while self.dirty:
                cell = self.dirty.pop()
                on = [e for e in self.edges_of[cell] if self.state.get(e) is True]
                unknown = [e for e in self.edges_of[cell] if e not in self.state]
                if len(on) > 2 or len(on) + len(unknown) < 2:
                    return False
                if unknown and len(on) == 2:
                    for e in unknown:
                        self.set(e, False)
                elif unknown and len(on) + len(unknown) == 2:
                    for e in unknown:
                        self.set(e, True)
            # Rule 2: never close a loop early.
            changed = self.no_early_loops()
            if changed is None:                   # Contradiction
                return False
            if not changed:
                break
        return self.still_connected()

    def no_early_loops(self):
        """Follow each chain of wired edges. A finished loop smaller than the
        board is a contradiction; an undecided edge joining a chain's two ends
        would close one, so it must be off.
        Returns None on a contradiction, otherwise whether anything changed."""
        seen, changed = set(), False
        for start in self.cells:
            if start in seen:
                continue
            # Collect the chain through `start` using wired edges.
            chain, stack = [], [start]
            seen.add(start)
            while stack:
                cell = stack.pop()
                chain.append(cell)
                for e in self.edges_of[cell]:
                    if self.state.get(e) is True:
                        (other,) = e - {cell}
                        if other not in seen:
                            seen.add(other)
                            stack.append(other)
            if len(chain) == 1:
                continue
            ends = [c for c in chain if sum(self.state.get(e) is True for e in self.edges_of[c]) < 2]
            if not ends:                              # A closed loop
                if len(chain) < len(self.cells):
                    return None
                continue
            a, b = ends
            closing = frozenset({a, b})
            if closing in self.edges_of[a] and closing not in self.state and len(chain) < len(self.cells):
                self.set(closing, False)
                changed = True
        return changed

    def still_connected(self):
        """All tiles must stay reachable through edges that aren't ruled out."""
        start = self.cells[0]
        seen, queue = {start}, deque([start])
        while queue:
            cell = queue.popleft()
            for e in self.edges_of[cell]:
                if self.state.get(e) is not False:
                    (other,) = e - {cell}
                    if other not in seen:
                        seen.add(other)
                        queue.append(other)
        return len(seen) == len(self.cells)

    def solve(self):
        if not self.initial() or not self.propagate():
            return None
        return self.search()

    def search(self):
        # Branch on an undecided edge at a chain end (a tile with one wire),
        # where the choice matters most.
        choice = None
        for cell in self.cells:
            on = sum(self.state.get(e) is True for e in self.edges_of[cell])
            unknown = [e for e in self.edges_of[cell] if e not in self.state]
            if unknown:
                if on == 1:
                    choice = unknown[0]
                    break
                choice = choice or unknown[0]
        if choice is None:
            return dict(self.state)
        for value in (True, False):
            saved = dict(self.state)
            self.dirty = set()
            self.set(choice, value)
            if self.propagate():
                result = self.search()
                if result is not None:
                    return result
            self.state = saved
        return None

    def shapes(self, state):
        out = {}
        for cell in self.cells:
            dirs = frozenset(d for d in DIRS if state.get(self.edge(cell, d)) is True)
            out[cell] = DIRS_TO_SHAPE[dirs]
        return out


def print_time(rows):
    board = Board(rows)
    state = board.solve()
    if state is None:
        raise ValueError("No single loop fits this mainboard")
    return sum(BASE_COST[s] * (1 + r + 1000 * c) for (r, c), s in board.shapes(state).items())


grid = parse_grid(get_data(day=9, year=2026))

# --- Part 1: deduce what the local rules force ---
part1_masks = initial_masks(grid)
init_q = deque(
    (r, c)
    for r in range(len(grid))
    for c in range(len(grid[0]))
    if part1_masks[r][c] != 0
)
if not propagate(part1_masks, init_q):
    raise ValueError("Initial mainboard constraints are inconsistent")
print(f"Part 1: {score_masks(part1_masks)}")

# --- Part 2: complete the board as one loop ---
print(f"Part 2: {print_time(grid)}")
