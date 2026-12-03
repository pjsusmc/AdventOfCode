# Advent of Code 2026, Day 2: Fulminating Farmland
from collections import Counter
from aocd import get_data

TRACK = "roygbv"


def step_distance(pos: int, target: str, track: str = TRACK) -> int:
    """Distance from `pos` to the next `target` waypoint; a full lap if already on it."""
    if target not in track:
        raise ValueError(f"Unknown waypoint color {target!r} for track {track!r}")
    delta = (track.index(target) - pos) % len(track)
    return delta or len(track)          # 0 means we're on it: go all the way round


def total_distance(program: str, track: str = TRACK) -> int:
    """Simulate following `program` starting at the red waypoint (position 0)."""
    pos = 0
    for color in program:
        pos += step_distance(pos, color, track)
    return pos                          # Starting at 0, distance travelled = final position


def max_rearranged_distance(program: str, track: str = TRACK) -> int:
    """Rearrange `program` using the Elves' trick: at every move, use the
    remaining instruction that sends the robot furthest.

    From any position the six colours are at six different distances (1 to 6),
    so the furthest choice is always unique and needs no tie-breaking.
    """
    remaining = Counter(program)
    pos = 0
    while remaining:
        best = max(remaining, key=lambda color: step_distance(pos, color, track))
        pos += step_distance(pos, best, track)
        remaining[best] -= 1
        if not remaining[best]:
            del remaining[best]         # Used up: stop considering it
    return pos


program = get_data(day=2, year=2026).strip()

print(f"Part 1: {total_distance(program)}")
print(f"Part 2: {max_rearranged_distance(program)}")
