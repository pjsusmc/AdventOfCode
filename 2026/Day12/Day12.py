# Advent of Code 2026, Day 12: Unfathomable Workshop
import heapq
from collections import deque
from functools import cache
from aocd import get_data

EXPANSIONS = 8
SIDES = ("LEFT", "RIGHT", "UP", "DOWN")
Coord = tuple[int, int]
RoomSpec = tuple[list[str], list[str]]

# Stepping out through `side` lands on the neighbour's opposite side.
STEP_OUT: dict[str, tuple[str, int, int]] = {
    "LEFT": ("RIGHT", 0, -1),
    "RIGHT": ("LEFT", 0, 1),
    "UP": ("DOWN", -1, 0),
    "DOWN": ("UP", 1, 0),
}


def parse_rooms(text: str) -> tuple[dict[str, RoomSpec], int]:
    """Parse room blocks into `{name: (recursive_grid, mundane_grid)}` and grid size."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.strip() for line in normalized.split("\n")]

    rooms: dict[str, RoomSpec] = {}
    idx = 0
    n = len(lines)

    while idx < n:
        if not lines[idx]:
            idx += 1
            continue

        header = lines[idx]
        if not (header.startswith('Room "') and header.endswith('":')):
            raise ValueError(f"Expected room header, got: {header!r}")
        name = header.removeprefix('Room "').removesuffix('":')
        idx += 1

        while idx < n and not lines[idx]:
            idx += 1

        recursive: list[str] = []
        while idx < n and lines[idx]:
            recursive.append(lines[idx])
            idx += 1

        while idx < n and not lines[idx]:
            idx += 1

        mundane: list[str] = []
        while idx < n and lines[idx]:
            mundane.append(lines[idx])
            idx += 1

        if not recursive or not mundane:
            raise ValueError(f"Incomplete room definition for {name!r}")

        size = len(recursive)
        if any(len(r) != size for r in recursive) or len(mundane) != size or any(len(r) != size for r in mundane):
            raise ValueError(f"Non-square or mismatched grids in room {name!r}")

        rooms[name] = (recursive, mundane)

    if not rooms:
        raise ValueError("No rooms found in schematic")

    size = len(next(iter(rooms.values()))[0])
    if any(len(recursive) != size for recursive, _ in rooms.values()):
        raise ValueError("All rooms must be the same size")
    return rooms, size


def edge_cell(side: str, i: int, size: int) -> Coord:
    """Return the `i`-th cell along `side` of a `size x size` grid."""
    if side == "LEFT":
        return (i, 0)
    if side == "RIGHT":
        return (i, size - 1)
    if side == "UP":
        return (0, i)
    if side == "DOWN":
        return (size - 1, i)
    raise ValueError(f"Unknown side: {side!r}")


def door_distances(walls: list[str], size: int) -> dict[tuple[str, str], int]:
    """Return shortest step counts between doorways of a mundane room."""
    doors: dict[str, Coord] = {}
    for side in SIDES:
        cells = [edge_cell(side, i, size) for i in range(size)]
        openings = [(r, c) for r, c in cells if walls[r][c] == "."]
        if len(openings) != 1:
            raise ValueError(f"Expected one door on the {side} wall, found {len(openings)}")
        doors[side] = openings[0]

    dist: dict[tuple[str, str], int] = {}
    for side, start in doors.items():
        seen: dict[Coord, int] = {start: 0}
        queue: deque[Coord] = deque([start])
        while queue:
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (r + dr, c + dc)
                if 0 <= nxt[0] < size and 0 <= nxt[1] < size and walls[nxt[0]][nxt[1]] == "." and nxt not in seen:
                    seen[nxt] = seen[(r, c)] + 1
                    queue.append(nxt)
        for other, cell in doors.items():
            if other != side and cell in seen:
                dist[(side, other)] = seen[cell]
    return dist


def make_solver(rooms: dict[str, RoomSpec], size: int):
    """Build a memoized hierarchical solver for crossing recursive rooms."""
    doors = {name: door_distances(mundane, size) for name, (_, mundane) in rooms.items()}

    @cache
    def crossing(name: str, level: int, start: str, end: str) -> int | None:
        """Fewest steps to cross room `name` at `level` from `start` side to `end` side."""
        if name not in rooms:
            raise KeyError(f"Unknown room name: {name!r}")
        if level == 0:
            return doors[name].get((start, end))

        grid = rooms[name][0]
        heap: list[tuple[int, int, int, str]] = [
            (0, *edge_cell(start, i, size), start) for i in range(size)
        ]
        heapq.heapify(heap)
        goals = {(*edge_cell(end, i, size), end) for i in range(size)}
        seen: set[tuple[int, int, str]] = set()

        while heap:
            d, r, c, side = heapq.heappop(heap)
            if (r, c, side) in goals:
                return d
            if (r, c, side) in seen:
                continue
            seen.add((r, c, side))

            for new_side in SIDES:
                if new_side != side:
                    cost = crossing(grid[r][c], level - 1, side, new_side)
                    if cost is not None:
                        heapq.heappush(heap, (d + cost, r, c, new_side))

            arrive, dr, dc = STEP_OUT[side]
            nr, nc = r + dr, c + dc
            if 0 <= nr < size and 0 <= nc < size:
                heapq.heappush(heap, (d + 1, nr, nc, arrive))

        return None

    return crossing


if __name__ == "__main__":
    rooms, size = parse_rooms(get_data(day=12, year=2026))
    crossing = make_solver(rooms, size)
    # T's own grid is level 1; each recursive expansion adds a level.
    answer = crossing("T", EXPANSIONS + 1, "LEFT", "RIGHT")
    if answer is None:
        raise ValueError("No valid path found from LEFT to RIGHT")
    print(f"Part 1: {answer}")
