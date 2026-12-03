# Advent of Code 2026, Day 1: Dusty Shed (Parts 1 & 2)
import math
from collections import Counter
from aocd import get_data


def parse_ids(text: str) -> list[int]:
    """Parse whitespace-separated integer IDs from puzzle input."""
    return [int(token) for token in text.split()]


def extreme_id_product(ids: list[int], *, least_common: bool = False) -> int:
    """Multiply the 3 most common (or 3 least common) IDs in ids."""
    counts = Counter(ids)
    if len(counts) < 3:
        raise ValueError(f"Expected at least 3 distinct IDs, got {len(counts)}")

    # Rank IDs by how often they appear: most common first, or least common first.
    ranked = sorted(counts.items(), key=lambda pair: pair[1], reverse=not least_common)

    # The puzzle gives no tie-break rule, so make sure the top 3 are unambiguous.
    if len(ranked) > 3 and ranked[2][1] == ranked[3][1]:
        raise ValueError(f"Tie at third place: {ranked[2]} and {ranked[3]}")

    return math.prod(item_id for item_id, _ in ranked[:3])


ids = parse_ids(get_data(day=1, year=2026))

print(f"Part 1: {extreme_id_product(ids)}")
print(f"Part 2: {extreme_id_product(ids, least_common=True)}")
