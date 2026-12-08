# Advent of Code 2026, Day 8: Word Pass
from dataclasses import dataclass
from functools import cache
import math
from aocd import get_data

PART2_SHIFT = 100_000_000_000_000


@dataclass(frozen=True)
class PuzzleInput:
    seed: str
    start: int
    length: int


def parse_input(text: str) -> PuzzleInput:
    """Parse `Seed`, `Password start`, and `Password length` from puzzle input."""
    seed = ""
    start = 0
    length = 0
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("Seed:"):
            seed = line.split(":", maxsplit=1)[1].strip()
        elif line.startswith("Password start:"):
            start = int(line.split(":", maxsplit=1)[1].strip())
        elif line.startswith("Password length:"):
            length = int(line.split(":", maxsplit=1)[1].strip())
    if not seed or start <= 0 or length <= 0:
        raise ValueError(f"Incomplete puzzle input:\n{text}")
    return PuzzleInput(seed=seed, start=start, length=length)


def build_password_reader(seed: str):
    """Return a cached function `password_at(start, length)` using 1-based indexing."""
    base_len = len(seed)

    def step_end_length(n: int) -> int:
        return base_len + n * (n + 1) // 2

    def find_step(pos: int) -> int:
        """Smallest `n >= 1` such that `step_end_length(n) >= pos > base_len`."""
        # Solve n*(n+1)/2 >= pos - base_len approximately, then adjust.
        target = pos - base_len
        n = max(1, (math.isqrt(8 * target + 1) - 1) // 2)
        while step_end_length(n - 1) >= pos:
            n -= 1
        while step_end_length(n) < pos:
            n += 1
        return n

    @cache
    def char_at(pos: int) -> str:
        if pos <= base_len:
            return seed[pos - 1]
        step = find_step(pos)
        prev_end = step_end_length(step - 1)
        offset = pos - prev_end
        src_pos = 2 * step - offset
        return char_at(src_pos)

    def password_at(start: int, length: int) -> str:
        return "".join(char_at(pos) for pos in range(start, start + length))

    return password_at


puzzle = parse_input(get_data(day=8, year=2026))
password_at = build_password_reader(puzzle.seed)

print(f"Part 1: {password_at(puzzle.start, puzzle.length)}")
print(f"Part 2: {password_at(puzzle.start + PART2_SHIFT, puzzle.length)}")
