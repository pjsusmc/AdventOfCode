# Advent of Code 2026, Day 11: Sprawling Warehouse (Parts 1 & 2)
import math
from collections import defaultdict
from dataclasses import dataclass

from aocd import get_data

TARGET_ITEM = 2026
INF = math.inf


@dataclass(frozen=True)
class Instruction:
    op: str                      # "add" (acc = acc + X) or "sub" (acc = X - acc)
    operand: int
    cond_op: str | None = None   # "<" or ">"
    threshold: int | None = None


def parse_program(text: str) -> list[Instruction]:
    """Parse logistics software lines into validated `Instruction` records."""
    program: list[Instruction] = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        cond_op: str | None = None
        threshold: int | None = None

        if " if " in line:
            stmt, cond_part = line.split(" if ", maxsplit=1)
            cond_tokens = cond_part.split()
            if len(cond_tokens) != 3 or cond_tokens[0] != "acc" or cond_tokens[1] not in ("<", ">"):
                raise ValueError(f"Unrecognized condition in line: {line!r}")
            cond_op = cond_tokens[1]
            threshold = int(cond_tokens[2])
        else:
            stmt = line

        if not stmt.startswith("acc = "):
            raise ValueError(f"Unrecognized assignment in line: {line!r}")

        rhs = stmt[6:]
        if rhs.startswith("acc + "):
            op = "add"
            operand = int(rhs[6:])
        elif rhs.endswith(" - acc"):
            op = "sub"
            operand = int(rhs[:-6])
        else:
            raise ValueError(f"Unrecognized operation in line: {line!r}")

        program.append(Instruction(op=op, operand=operand, cond_op=cond_op, threshold=threshold))

    return program


def run_program(program: list[Instruction], initial_acc: int) -> int:
    """Execute `program` sequentially starting with `acc = initial_acc`."""
    acc = initial_acc
    for inst in program:
        if inst.cond_op == "<" and not (acc < inst.threshold):
            continue
        if inst.cond_op == ">" and not (acc > inst.threshold):
            continue

        if inst.op == "add":
            acc = acc + inst.operand
        elif inst.op == "sub":
            acc = inst.operand - acc
        else:
            raise ValueError(f"Invalid op: {inst.op!r}")

    return acc


def _split_for_condition(
    lo: float,
    hi: float,
    cond_op: str,
    threshold: int,
) -> tuple[tuple[float, float] | None, tuple[float, float] | None]:
    """Split integer range `[lo, hi]` into `(matched, unmatched)` for `acc < Y` or `acc > Y`.

    Bounds may be -inf / +inf. For integers, `acc < Y` means `acc <= Y - 1`
    and `acc > Y` means `acc >= Y + 1`.
    """
    if cond_op == "<":
        matched = (lo, min(hi, threshold - 1)) if lo <= threshold - 1 else None
        unmatched = (max(lo, threshold), hi) if hi >= threshold else None
        return matched, unmatched

    if cond_op == ">":
        matched = (max(lo, threshold + 1), hi) if hi >= threshold + 1 else None
        unmatched = (lo, min(hi, threshold)) if lo <= threshold else None
        return matched, unmatched

    raise ValueError(f"Unsupported condition operator: {cond_op!r}")


def _apply_op(lo: float, hi: float, op: str, operand: int) -> tuple[float, float]:
    """Transform integer range `[lo, hi]` by `acc + X` (shift) or `X - acc` (mirror)."""
    if op == "add":
        return lo + operand, hi + operand
    if op == "sub":
        # Mirroring reverses the bounds.
        return operand - hi, operand - lo
    raise ValueError(f"Unsupported operation: {op!r}")


def count_matching_location_ids(program: list[Instruction], target_item: int) -> int:
    """Count how many integer location IDs produce `target_item`.

    Tracks, for every acc value, how many starting IDs currently map to it, stored as
    non-overlapping (lo, hi, count) pieces. Pieces are merged after every instruction,
    so the list grows by O(1) per line instead of doubling at each condition.
    """
    segs: list[tuple[float, float, int]] = [(-INF, INF, 1)]   # every integer ID, once

    for inst in program:
        pieces: list[tuple[float, float, int]] = []
        for lo, hi, count in segs:
            if inst.cond_op is None:
                matched, unmatched = (lo, hi), None
            else:
                matched, unmatched = _split_for_condition(lo, hi, inst.cond_op, inst.threshold)

            if matched is not None:
                new_lo, new_hi = _apply_op(matched[0], matched[1], inst.op, inst.operand)
                pieces.append((new_lo, new_hi, count))
            if unmatched is not None:
                pieces.append((unmatched[0], unmatched[1], count))

        # Merge overlapping pieces, summing counts (sweep over start/end events).
        events: dict[float, int] = defaultdict(int)
        for lo, hi, count in pieces:
            events[lo] += count
            events[hi + 1] -= count

        keys = sorted(events)
        segs = []
        running = 0
        for k, nxt in zip(keys, keys[1:]):
            running += events[k]
            if running:
                if segs and segs[-1][2] == running and segs[-1][1] == k - 1:
                    segs[-1] = (segs[-1][0], nxt - 1, running)   # join equal neighbours
                else:
                    segs.append((k, nxt - 1, running))

    return sum(count for lo, hi, count in segs if lo <= target_item <= hi)


if __name__ == "__main__":
    program = parse_program(get_data(day=11, year=2026))
    print(f"Part 1: {run_program(program, TARGET_ITEM)}")
    print(f"Part 2: {count_matching_location_ids(program, TARGET_ITEM)}")
