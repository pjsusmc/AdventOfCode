def is_valid_passphrase(words: list[str], key=str) -> bool:
    """True if no two words have the same key."""
    keys = [key(w) for w in words]
    return len(keys) == len(set(keys))


def sorted_letters(word: str) -> str:
    """Anagrams share the same sorted letters: 'listen' -> 'eilnst'."""
    return "".join(sorted(word))


print(f"Part 1: {sum(is_valid_passphrase(p) for p in passphrases)}")
print(f"Part 2: {sum(is_valid_passphrase(p, sorted_letters) for p in passphrases)}")