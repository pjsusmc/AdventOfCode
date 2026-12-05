# Advent of Code 2026, Day 5: Rhythmic Factory
from collections import deque
from typing import Callable
from aocd import get_data

MAX_DISPLAY = 9999                      # Part 2: the screen shows at most four digits


def parse_button(label: str) -> Callable[[int], int]:
    """Turn a label such as '[*9]' into a function from old value to new value."""
    inner = label[1:-1]
    if inner == "oct":
        return lambda x: int(oct(x)[2:])          # oct(123) is '0o173'
    if inner == "bksp":
        return lambda x: x // 10                  # One digit becomes 0
    if inner.startswith("*"):
        n = int(inner[1:])
        return lambda x: x * n
    if inner.startswith("/"):
        n = int(inner[1:])
        return lambda x: x // n
    if "->" in inner:
        old, new = inner.split("->")
        return lambda x: int(str(x).replace(old, new))
    if inner.isdigit():
        # Append the digits; a screen showing 0 is replaced instead.
        return lambda x: int(str(x) + inner) if x else int(inner)
    raise ValueError(f"Unknown button: {label}")


def reachable_in(buttons, presses: int) -> set[int]:
    """Every value reachable from 0 in at most `presses` presses (no screen limit)."""
    reached = frontier = {0}
    for _ in range(presses):
        frontier = {press(x) for x in frontier for press in buttons}
        reached |= frontier
    return reached


def reachable_on_screen(buttons, limit: int = MAX_DISPLAY) -> set[int]:
    """Every value reachable from 0 with any number of presses, where a press
    that would go past `limit` does nothing."""
    seen = {0}
    queue = deque([0])
    while queue:
        x = queue.popleft()
        for press in buttons:
            y = press(x)
            if y <= limit and y not in seen:      # Too big: the button does nothing
                seen.add(y)
                queue.append(y)
    return seen


buttons = [parse_button(label) for label in get_data(day=5, year=2026).split()]

print(f"Part 1: {sum(reachable_in(buttons, 3))}")
print(f"Part 2: {sum(reachable_on_screen(buttons))}")
