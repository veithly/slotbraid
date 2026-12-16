# slotbraid

A volunteer rota has five slots and a list of eligible people for each
slot. How many slots can you fill with different people? If you cannot
fill them all, which part of the rota explains the shortage?

    >>> from slotbraid import allocate, verify
    >>> rota = [['Ann', 'Bo'], ['Ann'], ['Bo'], ['Cy'], []]
    >>> plan = allocate(rota)
    >>> plan.pairs
    ((0, 'Bo'), (1, 'Ann'), (3, 'Cy'))
    >>> plan.bottleneck
    (0, 1, 2, 4)
    >>> verify(rota, plan)
    True

Slots 0, 1, 2 and 4 have just two distinct eligible people between them.
At least two slots must be left empty. The proposed assignments leave
exactly two empty, so no rearrangement can improve on them.

Copy `slotbraid.py` into a Python 3.10+ project. No dependencies.
The sole input is an iterable of rows, each an iterable of hashable
candidate identifiers. Rows are numbered from zero. Repeated identifiers
are ignored within a row. Identity follows Python dictionary behavior,
so e.g. 1 and True refer to the same candidate. Single-use generators
must be recreated before running the verifier.

`allocate` processes slots in input order. It performs a breadth-first
search for a free candidate, reassigning incumbents when necessary.
Results are reproducible for a given iteration order. This optimizes
only the number of staffed slots, not candidate preferences or fairness.

### Why the result is optimal

Adding a slot can increase the maximum by at most one. If the previous
matching was optimal, any path to increase it must start at the new
slot: an augmenting path from an older slot could not traverse the
unmatched new slot. Inductively the final matching is maximum.

One last alternating search starts at every unmatched slot. Every
reachable candidate has a matching owner, or there would be another
augmenting path. All these owners are reached, and every reached slot
other than the initial ones is such an owner. Thus the returned set of
slots has a shortage exactly equal to the number of unfilled slots.
For a complete allocation the bottleneck is empty.

`verify` independently checks feasibility and the shortage identity.
It accepts any optimal assignment with a valid tight certificate.
After materializing the input, with S slots and E distinct options
across rows, allocation takes O(S(S+E)) expected time and O(S+E) space.
Verification takes O(S+E) expected time for a well-formed plan.

Run `python -m unittest -v` and `python -m doctest README.md`.
The tests include all 4,096 four-slot, three-candidate instances,
500 seeded comparisons with a separate optimizer, and a 4,001-slot
rerouting chain. MIT licensed.
