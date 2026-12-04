# Advent of Code 2026, Day 4: Perilous Pier
from aocd import get_data


def parse_barcodes(text: str) -> list[str]:
    """Return non-empty barcode lines from the puzzle input."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def min_instructions(barcode: str) -> int:
    """Return the shortest repeating instruction length that matches `barcode`.

    A period works if every position with the same index mod period has the
    same letter. '?' is a wildcard: it matches anything and fixes nothing.
    """
    for period in range(1, len(barcode) + 1):
        pattern: list[str | None] = [None] * period
        for idx, ch in enumerate(barcode):
            if ch == "?":
                continue
            slot = idx % period
            if pattern[slot] is None:
                pattern[slot] = ch
            elif pattern[slot] != ch:
                break                   # Conflict: this period can't work
        else:
            return period               # No conflicts: shortest period found
    return 0                            # Only reached for an empty barcode


def total_instructions(barcodes: list[str]) -> int:
    """Sum the minimum instructions needed across all barcodes."""
    return sum(min_instructions(code) for code in barcodes)


barcodes = parse_barcodes(get_data(day=4, year=2026))
print(f"Part 1: {total_instructions(barcodes)}")
print(f"Part 2: {min_instructions(''.join(barcodes))}")
