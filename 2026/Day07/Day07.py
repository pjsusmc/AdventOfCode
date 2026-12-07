# Advent of Code 2026, Day 7: Lava Flows
from dataclasses import dataclass
from fractions import Fraction
from aocd import get_data

Coord = tuple[int, int]


@dataclass(frozen=True)
class Rule:
    target: str
    kind: str  # "at", "offset", or "between"
    x: int = 0
    y: int = 0
    src_a: str = ""
    src_b: str = ""


def parse_rules(text: str) -> list[Rule]:
    """Parse location instruction lines into structured `Rule` records."""
    rules: list[Rule] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        target, rest = line.split(" is ", maxsplit=1)
        if rest.startswith("at "):
            x_str, y_str = rest[3:].split(",", maxsplit=1)
            rules.append(Rule(target=target, kind="at", x=int(x_str), y=int(y_str)))
        elif rest.startswith("between "):
            src_a, src_b = rest[8:].split(" and ", maxsplit=1)
            rules.append(Rule(target=target, kind="between", src_a=src_a, src_b=src_b))
        elif " from " in rest:
            delta_part, src = rest.split(" from ", maxsplit=1)
            dx_str, dy_str = delta_part.split(",", maxsplit=1)
            rules.append(
                Rule(
                    target=target,
                    kind="offset",
                    x=int(dx_str),
                    y=int(dy_str),
                    src_a=src,
                )
            )
        else:
            raise ValueError(f"Unrecognized instruction: {line!r}")
    return rules


def solve_linear_system(
    rows: list[list[Fraction]],
    rhs: list[Fraction],
    num_vars: int,
) -> dict[int, Fraction]:
    """Solve `rows * v = rhs` by Gauss-Jordan elimination over `Fraction`.

    Returns {variable index: value} for every variable the equations pin
    down exactly. Raises ValueError if the equations contradict each other.
    """
    aug = [row[:] + [b] for row, b in zip(rows, rhs)]
    m = len(aug)
    pivot_row = 0
    pivot_cols: list[int] = []

    for col in range(num_vars):
        if pivot_row >= m:
            break
        pivot = next(
            (r for r in range(pivot_row, m) if aug[r][col] != 0),
            None,
        )
        if pivot is None:
            continue

        aug[pivot_row], aug[pivot] = aug[pivot], aug[pivot_row]
        scale = aug[pivot_row][col]
        aug[pivot_row] = [val / scale for val in aug[pivot_row]]

        for r in range(m):
            if r != pivot_row and aug[r][col] != 0:
                factor = aug[r][col]
                aug[r] = [
                    aug[r][c] - factor * aug[pivot_row][c]
                    for c in range(num_vars + 1)
                ]

        pivot_cols.append(col)
        pivot_row += 1

    # Rows with no pivot read "0 = rhs": a non-zero rhs means the rules contradict.
    for r in range(pivot_row, m):
        if aug[r][num_vars] != 0:
            raise ValueError("The location instructions contradict each other")

    # A pivot variable is fixed only if its row involves no free variables;
    # otherwise its value depends on a choice the instructions never make.
    free = set(range(num_vars)) - set(pivot_cols)
    return {
        pcol: aug[r][num_vars]
        for r, pcol in enumerate(pivot_cols)
        if all(aug[r][c] == 0 for c in free)
    }


def resolve_locations(rules: list[Rule]) -> dict[str, tuple[Fraction, Fraction]]:
    """Resolve all known and linearly constrained `(x, y)` coordinates."""
    known: dict[str, tuple[Fraction, Fraction]] = {}
    remaining = list(rules)

    # First pass: direct & forward-resolvable rules
    while remaining:
        progressed = False
        next_remaining: list[Rule] = []
        for rule in remaining:
            if rule.kind == "at":
                known[rule.target] = (Fraction(rule.x), Fraction(rule.y))
                progressed = True
            elif rule.kind == "offset" and rule.src_a in known:
                sx, sy = known[rule.src_a]
                known[rule.target] = (sx + rule.x, sy + rule.y)
                progressed = True
            elif rule.kind == "between" and rule.src_a in known and rule.src_b in known:
                ax, ay = known[rule.src_a]
                bx, by = known[rule.src_b]
                known[rule.target] = ((ax + bx) / 2, (ay + by) / 2)
                progressed = True
            else:
                next_remaining.append(rule)
        remaining = next_remaining
        if not progressed:
            break               # Nothing more resolves directly: solve the rest below

    if not remaining:
        return known

    unknown_names: list[str] = []
    seen_unknown: set[str] = set()
    for rule in remaining:
        for name in (rule.target, rule.src_a, rule.src_b):
            if name and name not in known and name not in seen_unknown:
                seen_unknown.add(name)
                unknown_names.append(name)

    idx_of = {name: i for i, name in enumerate(unknown_names)}
    n_vars = len(unknown_names)

    rows_x: list[list[Fraction]] = []
    rhs_x: list[Fraction] = []
    rows_y: list[list[Fraction]] = []
    rhs_y: list[Fraction] = []

    def add_eq(
        axis: str,
        coeffs_map: dict[str, Fraction],
        constant: Fraction,
    ) -> None:
        row = [Fraction(0)] * n_vars
        total = constant
        for name, coeff in coeffs_map.items():
            if name in idx_of:
                row[idx_of[name]] += coeff
            elif name in known:
                val = known[name][0] if axis == "x" else known[name][1]
                total -= coeff * val
        if axis == "x":
            rows_x.append(row)
            rhs_x.append(total)
        else:
            rows_y.append(row)
            rhs_y.append(total)

    for rule in remaining:
        if rule.kind == "offset":
            add_eq("x", {rule.target: Fraction(1), rule.src_a: Fraction(-1)}, Fraction(rule.x))
            add_eq("y", {rule.target: Fraction(1), rule.src_a: Fraction(-1)}, Fraction(rule.y))
        elif rule.kind == "between":
            half = Fraction(1, 2)
            add_eq(
                "x",
                {rule.target: Fraction(1), rule.src_a: -half, rule.src_b: -half},
                Fraction(0),
            )
            add_eq(
                "y",
                {rule.target: Fraction(1), rule.src_a: -half, rule.src_b: -half},
                Fraction(0),
            )

    sol_x = solve_linear_system(rows_x, rhs_x, n_vars)
    sol_y = solve_linear_system(rows_y, rhs_y, n_vars)

    result = dict(known)
    for name, i in idx_of.items():
        if i in sol_x and i in sol_y:       # Only locations fixed on both axes
            result[name] = (sol_x[i], sol_y[i])

    return result


def format_location(locations: dict[str, tuple[Fraction, Fraction]], name: str) -> str:
    """Format a location as `x,y`, checking it's known and on whole numbers."""
    if name not in locations:
        raise ValueError(f"The instructions don't determine where {name} is")
    x, y = locations[name]
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"Non-integer coordinate: ({x}, {y})")
    return f"{int(x)},{int(y)}"


rules = parse_rules(get_data(day=7, year=2026))
locations = resolve_locations(rules)

print(f"Part 1: {format_location(locations, 'SHOVEL')}")
print(f"Part 2: {format_location(locations, 'X')}")
