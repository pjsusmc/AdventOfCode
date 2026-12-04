# Advent of Code 2026, Day 3: Foggy Forest
from itertools import product
from aocd import get_data


def parse_trees(text: str) -> set[tuple[int, int]]:
    """Set of (row, col) positions holding a tree."""
    return {
        (r, c)
        for r, line in enumerate(text.strip().splitlines())
        for c, ch in enumerate(line)
        if ch == "#"
    }


def count_squares(trees: set[tuple[int, int]]) -> tuple[int, int]:
    """Return (grid-aligned squares, squares at any rotation).

    Treat each pair of trees (a, b) as one side of a square, going a -> b.
    Turning that side 90 degrees gives the other two corners. Every square
    has four such sides, pointing in four directions 90 degrees apart, and
    exactly one of them has dr >= 0 and dc > 0, so counting only that side
    counts each square exactly once.
    """
    aligned = rotated = 0
    for (r0, c0), (r1, c1) in product(trees, repeat=2):
        dr, dc = r1 - r0, c1 - c0
        if dr < 0 or dc <= 0:
            continue                              # Not this square's chosen side
        # Turn the side (dr, dc) by 90 degrees to (dc, -dr) for the other corners
        if (r1 + dc, c1 - dr) in trees and (r0 + dc, c0 - dr) in trees:
            rotated += 1
            if dr == 0:                           # A horizontal side: grid-aligned
                aligned += 1
    return aligned, rotated


trees = parse_trees(get_data(day=3, year=2026))
part1, part2 = count_squares(trees)

print(f"Part 1: {part1}")
print(f"Part 2: {part2}")
