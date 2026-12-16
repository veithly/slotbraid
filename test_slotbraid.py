import itertools
import random
import unittest
from slotbraid import allocate, verify, Plan


def optimum(rows):
    # Independent subset DP over occupied candidates, with explicit omission.
    feasible = {frozenset()}
    for row in rows:
        feasible |= {prev | {p} for prev in feasible for p in row if p not in prev}
    return max(map(len, feasible))


class StaffingTests(unittest.TestCase):
    def check(self, rows):
        p = allocate(rows)
        self.assertTrue(verify(rows, p))
        self.assertEqual(len(p.pairs), optimum(rows))
        self.assertEqual(len(rows) - len(p.pairs),
                         len(p.bottleneck) - len({x for i in p.bottleneck for x in rows[i]}))

    def test_all_four_by_three(self):
        for mask in range(4096):
            self.check([[j for j in range(3) if mask & (1 << (3 * i + j))]
                        for i in range(4)])

    def test_generated(self):
        rng = random.Random(814)
        for _ in range(500):
            self.check([[rng.randrange(7) for _ in range(rng.randrange(8))]
                        for _ in range(rng.randrange(10))])

    def test_chain_without_recursion(self):
        n = 4000
        rows = [[i, i + 1] for i in range(n)] + [[0]]
        p = allocate(rows)
        self.assertEqual([q for _, q in p.pairs], list(range(1, n + 1)) + [0])
        self.assertTrue(verify(rows, p))

    def test_iterators_and_labels(self):
        rows = [[None, 'u', None], [None], [('v', 1)], [], ['u']]
        p = allocate(iter(row) for row in rows)
        self.assertEqual(p.bottleneck, (0, 1, 3, 4))
        self.assertEqual(len(p.pairs), 3)
        self.assertTrue(verify(rows, p))
        self.assertEqual(p, allocate(rows))
        self.assertEqual(allocate([]), Plan((), ()))

    def test_tampering(self):
        rows = [['u', 'v'], ['u'], []]
        self.assertTrue(verify(rows, Plan(((0, 'v'), (1, 'u')), (2,))))
        for pairs, cut in [
            (((0, 'v'),), (2,)),
            (((0, 'u'), (1, 'u')), (2,)),
            (((0, 'v'), (0, 'u')), (2,)),
            (((0, 'u'), (1, 'v')), (2,)),
            (((0, 'v'), (1, 'u')), (2, 2)),
            (((0, 'v'), (1, 'u')), (3,)),
            (((0, 'v'), (1, 'u')), ()),
            (((True, 'u'),), (2,)),
            (((-1, 'v'),), (2,)),
            (((0, []),), (2,)),
        ]:
            self.assertFalse(verify(rows, Plan(pairs, cut)))
        self.assertFalse(verify(rows, None))

    def test_unhashable(self):
        with self.assertRaises(TypeError):
            allocate([[[]]])

    def test_row_permutations(self):
        rows = [[0, 1], [0, 1], [2], [1], []]
        for reordered in itertools.permutations(rows):
            self.check(reordered)


if __name__ == '__main__':
    unittest.main()
