"""Maximum one-to-one staffing plus an independently checkable shortage."""

from collections import deque
from collections.abc import Hashable, Iterable
from dataclasses import dataclass

Rows = Iterable[Iterable[Hashable]]


@dataclass(frozen=True)
class Plan:
    """A matching and a set of slots certifying that its size is optimal."""

    pairs: tuple[tuple[int, Hashable], ...]
    bottleneck: tuple[int, ...]


def _rows(options: Rows) -> list[tuple[Hashable, ...]]:
    # Preserve stable iteration order; duplicate candidates carry no extra capacity.
    return [tuple(dict.fromkeys(row)) for row in options]


def allocate(options: Rows) -> Plan:
    """Match as many slots as possible, using each candidate at most once."""
    rows = _rows(options)
    supply: dict[Hashable, int] = {}
    picks: dict[int, Hashable] = {}

    def search(seeds: Iterable[int]) -> set[int] | None:
        seen = dict.fromkeys(seeds)
        queue = deque(seen)
        via: dict[Hashable, int] = {}
        while queue:
            slot = queue.popleft()
            for person in rows[slot]:
                if person in via:
                    continue
                via[person] = slot
                if person not in supply:
                    # Reverse the alternating chain, ending at its unstaffed root.
                    while True:
                        slot = via[person]
                        supply[person] = slot
                        if slot not in picks:
                            picks[slot] = person
                            return None
                        picks[slot], person = person, picks[slot]
                owner = supply[person]
                if owner not in seen:
                    seen[owner] = None
                    queue.append(owner)
        return set(seen)

    for slot in range(len(rows)):
        search([slot])
    # A simultaneous scan from every unstaffed slot exposes a tight shortage.
    cut = search(slot for slot in range(len(rows)) if slot not in picks)
    if cut is None:
        raise RuntimeError("unexpected augmenting path after maximum matching")
    return Plan(tuple((j, picks[j]) for j in range(len(rows)) if j in picks),
                tuple(j for j in range(len(rows)) if j in cut))


def verify(options: Rows, plan: Plan) -> bool:
    """Check feasibility and optimality without solving another matching problem."""
    rows = _rows(options)
    if not isinstance(plan, Plan):
        return False

    def valid(i: int) -> bool:
        return type(i) is int and 0 <= i < len(rows)

    used = set()
    slots = set()
    try:
        for j, person in plan.pairs:
            if (not valid(j) or j in slots or person in used
                    or person not in rows[j]):
                return False
            slots.add(j)
            used.add(person)
        cut = set(plan.bottleneck)
        if len(cut) != len(plan.bottleneck) or not all(map(valid, cut)):
            return False
        pool = {person for j in cut for person in rows[j]}
        return len(cut) - len(pool) == len(rows) - len(slots)
    except (TypeError, ValueError):
        return False
