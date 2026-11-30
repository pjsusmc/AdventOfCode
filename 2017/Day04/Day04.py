# Advent of Code 2017, Day 4: High-Entropy Passphrases
from aocd import get_data


def parse_passphrases(text: str) -> list[list[str]]:
    """Split non-empty lines into lists of whitespace-separated words."""
    return [line.split() for line in text.splitlines() if line.strip()]


def is_valid_passphrase(words: list[str], *, reject_anagrams: bool = False) -> bool:
    """Return True if words contain no duplicates (or no anagrams when reject_anagrams=True)."""
    keys = ["".join(sorted(w)) for w in words] if reject_anagrams else words
    return len(keys) == len(set(keys))


def count_valid(passphrases: list[list[str]], *, reject_anagrams: bool = False) -> int:
    """Count valid passphrases under the Part 1 or Part 2 rule."""
    return sum(
        is_valid_passphrase(words, reject_anagrams=reject_anagrams)
        for words in passphrases
    )


passphrases = parse_passphrases(get_data(day=4, year=2017))

print(f"Part 1: {count_valid(passphrases, reject_anagrams=False)}")
print(f"Part 2: {count_valid(passphrases, reject_anagrams=True)}")