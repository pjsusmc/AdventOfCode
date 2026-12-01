# Advent of Code 2026, Day 1: Dusty Shed (Parts 1 & 2)
from collections import Counter
import math
from aocd import get_data


def parse_ids(text: str) -> list[int]:
    """Parse whitespace-separated integer IDs from puzzle input."""
    return [int(token) for token in text.split()]


def extreme_id_product(ids: list[int], *, least_common: bool = False) -> int:
    """Multiply the 3 most common (or 3 least common) IDs in ids."""
    counts = Counter(ids)
    if len(counts) < 3:
        raise ValueError(f"Expected at least 3 distinct IDs, got {len(counts)}")

    if least_common:
        # Sort by ascending frequency, breaking ties deterministically by smaller ID
        selected = sorted(counts.items(), key=lambda pair: (pair[1], pair[0]))[:3]
    else:
        selected = counts.most_common(3)

    return math.prod(item_id for item_id, _ in selected)


ids = parse_ids(get_data(day=1, year=2026))

print(f"Part 1: {extreme_id_product(ids, least_common=False)}")
print(f"Part 2: {extreme_id_product(ids, least_common=True)}")
