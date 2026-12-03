# Stdlib-only deterministic check for rank 390 (written by agent_10). No network, no file writes.
import itertools, collections
from collections import Counter, defaultdict
from itertools import groupby
from operator import itemgetter

orig = [('a', 3), ('b', 2), ('c', 1), ('d', 3), ('e', 2), ('f', 3)]
expected = [('c', 1), ('b', 2), ('e', 2), ('a', 3), ('d', 3), ('f', 3)]

# V1 / reference: Counter + key lookup
x = list(orig); sizes = Counter(l for _, l in x); r = x.sort(key=lambda t: sizes[t[1]])
assert r is None and x == expected, x
# defaultdict fallback
x = list(orig); sizes = defaultdict(int)
for _, l in x: sizes[l] += 1
x.sort(key=lambda t: sizes[t[1]]); assert x == expected
# V2: groupby over sorted list, groups as lists, sort groups by len
groups = [list(g) for _, g in groupby(sorted(orig, key=itemgetter(1)), key=itemgetter(1))]
assert groups.sort(key=len) is None
assert [i for g in groups for i in g] == expected
# non-trivial case where group sizes differ from labels, to show stability
data = [('a','x'),('b','y'),('c','x'),('d','z'),('e','y'),('f','x')]
s = Counter(l for _, l in data); d1 = list(data); d1.sort(key=lambda t: s[t[1]])
assert d1 == [('d','z'),('b','y'),('e','y'),('a','x'),('c','x'),('f','x')], d1
# empty list reason: groupby returns an iterator, the for loop consumes it
sil = sorted(orig, key=itemgetter(1)); g = groupby(sil, key=itemgetter(1))
for k, v in g: pass
assert sorted(g, key=lambda x: len(list(x[1]))) == []
assert iter(g) is g
# no Counter in itertools (V4 false claim); Counter lives in collections
assert not hasattr(itertools, 'Counter') and hasattr(collections, 'Counter')
try:
    exec("from itertools import Counter"); raise SystemExit("unexpected")
except ImportError: pass
# list.sort returns None, not the sorted list (V3 false claim)
assert list(orig).sort() is None
print("all checks passed")
