"""Finite diagnostics for stability.tex. Run with assertions in Python 3.10+."""
from collections import Counter
from functools import lru_cache
from math import comb, isqrt
import json


def edge(x, y, t):
    d = abs(x-y)
    return d >= t and x % d == 0


def solve(N, t):
    """Independence polynomial, using edges between consecutive multiples."""
    nb = [0]*N
    for d in range(t, N//2+1):
        for a in range(d, N-d+1, d):
            nb[a-1] |= 1 << (a+d-1)
            nb[a+d-1] |= 1 << (a-1)

    @lru_cache(None)
    def rec(mask):
        if not mask:
            return (1,)
        i = max((i for i in range(N) if mask >> i & 1),
                key=lambda j: (nb[j] & mask).bit_count())
        rest = mask ^ (1 << i)
        left = rec(rest)
        right = rec(rest & ~nb[i])
        c = [0]*max(len(left), 1+len(right))
        for j, v in enumerate(left):
            c[j] += v
        for j, v in enumerate(right):
            c[j+1] += v
        return tuple(c)

    return rec((1 << N)-1)


def small():
    totals = Counter()
    rows = []
    for N in range(3, 33):
        for t in (2, 3, 4, 6, 8):
            odds = set(range(1, N+1, 2))
            evens = list(range(2, N+1, 2))
            ng = {x: {z for z in odds if edge(x, z, t)} for x in evens}
            leaves = {y for y in evens if len(ng[y]) == 1}
            even_adj = {y: {x for x in evens if edge(x, y, t)} for y in evens}
            coeffs = [tuple(comb(a, k) for k in range(a+1))
                      for a in range(len(odds)+1)]
            poly = [0]*(N+1)
            hist = Counter()
            least = N
            M = -1
            cases = 0

            def visit(S, start):
                nonlocal least, M, cases
                cases += 1
                cnt = Counter(z for y in S for z in ng[y])
                removable = {y for y in S & leaves if cnt[next(iter(ng[y]))] == 1}
                core = S - removable
                undo = {z for y in removable for z in ng[y]}
                assert len(undo) == len(removable)
                assert all(not (ng[y] & undo) for y in core)
                assert len(cnt) == len(undo) + len({z for y in core for z in ng[y]})
                # All completions by odds, not only those of maximum size.
                available = len(odds) - len(cnt)
                for k, coefficient in enumerate(coeffs[available]):
                    poly[len(S)+k] += coefficient
                size = len(S)+available
                if size > M:
                    M = size
                    least = N
                    hist.clear()
                if size == M:
                    hist[len(S)] += 1
                    least = min(least, len(core))
                if removable:
                    totals['with_exchange'] += 1
                if len(removable) >= 2:
                    totals['with_simultaneous_exchanges'] += 1
                if (S & leaves) - removable:
                    totals['with_shared_leaf'] += 1
                for j in range(start, len(evens)):
                    y = evens[j]
                    if S.isdisjoint(even_adj[y]):
                        visit(S | {y}, j+1)

            visit(set(), 0)
            exact = solve(N, t)
            assert M == len(exact)-1
            assert tuple(poly[:M+1]) == exact and not any(poly[M+1:])
            assert sum(hist.values()) == exact[-1] and least == min(hist)
            totals['instances'] += 1
            totals['independent_even_subsets'] += cases
            if N == 32:
                rows.append(dict(N=N, t=t, maximum=M, count=exact[-1],
                                 at_least_odds=sum(exact[len(odds):]),
                                 even_count_histogram=dict(hist)))
    return dict(totals=totals, examples=rows)


def candidates(N):
    """Test prime leaves at t=2. Include all p > sqrt(N) in the tested layers."""
    prime = bytearray([1])*(N+1)
    prime[:2] = bytes(2)
    for p in range(2, isqrt(N)+1):
        if prime[p]:
            prime[p*p::p] = bytes((N-p*p)//p+1)
    leaves = {}
    slots = set()
    seen = Counter()
    layers = Counter()
    for p in range(isqrt(N)+1, N//2+1):
        A = N//p
        if not prime[p] or A & (A-1) or 2*A*A > N:
            continue
        y = A*p
        z = y-p
        assert y <= N < y+p and edge(y, z, 2)
        assert z not in slots
        slots.add(z)
        leaves[y] = A
        layers[A] += 1
        # Enumerate *all* divisors of z = (A-1)p, p > A.
        for r in range(1, A):
            if (A-1) % r:
                continue
            for d in (r, r*p):
                if d < 2:
                    continue
                for v in (z-d, z+d):
                    if v == y or not 1 <= v <= N:
                        continue
                    assert edge(v, z, 2)
                    if v % p:
                        assert (A-1) % d == 0
                        assert N <= 2*A*(N-v) <= 6*N
                    seen[v] += 1
    assert max(seen.values(), default=0) <= 7
    pairs = {(y, x) for y, A in leaves.items() for x in (y-A, y+A)
             if x in leaves and leaves[x] > A}
    for y, x in pairs:
        assert edge(y, x, 2)
    if N <= 10000:
        assert {frozenset(pair) for pair in pairs} == {
            frozenset((y, x)) for y in leaves for x in leaves
            if x < y and edge(x, y, 2)}
    bad = {v for pair in pairs for v in pair}
    return dict(N=N, layers=dict(layers), candidates=len(leaves),
                edges=len(pairs), independent_after_deleting_endpoints=len(leaves)-len(bad),
                max_shared_incidence=max(seen.values(), default=0))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    print(json.dumps(dict(small=small(), prime_leaves=[
        candidates(10**k) for k in range(2, 7)]), indent=2, sort_keys=True))
