"""Finite diagnostics for the two statements of interior.tex. Python 3.10+.

This is not a proof assistant. No estimate in the paper assumes a test passes.
All divisibility, dyadic cutoff and finite-capacity tests use integer arithmetic.
Run 'python check.py' to regenerate checks.json on stdout.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import gcd, isqrt, lcm, prod
import json
import random

K = 4096


def dyadic(y):
    return y & -y


def odd(y):
    return y // dyadic(y)


def adjacent(x, y, t):
    d = abs(x - y)
    return d >= t and x % d == 0


def factor(n):
    """Trial division for the deliberately small factorizations in this file."""
    assert n > 0
    p, ret = 2, {}
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                e += 1
                n //= p
            ret[p] = e
        p = 3 if p == 2 else p + 2
    if n > 1:
        ret[n] = 1
    return ret


def pp(f):
    for p, a in f.items():
        for j in range(1, a + 1):
            yield p, j, p**j


def floor_div_pow2_range(lo, hi):
    """Powers of two in a closed interval of positive integers."""
    d = 1 << (lo - 1).bit_length()
    while d <= hi:
        yield d
        d *= 2


def in_cell(N, A, z):
    return (A - 1)*N < (A + 1)*z and A*z <= (A - 1)*N


def cell(N, t, y):
    """The unique possible interval I_A containing y, or None."""
    if y == N:
        return None
    h = (N - 1) // (N - y) + 1
    A = max(2, 1 << (h - 1).bit_length())
    if (A * rho_den(t))**2 <= N and in_cell(N, A, y):
        return A
    return None


@lru_cache(None)
def T(t):
    return lcm(*range(1, t))


def rho_den(t):
    return 4096 * T(t)**3


def flags(N, t, y, f=None):
    """The four membership tests for X_t(N), exactly as in Section 6.

    Precondition for optional f: the complete prime factorization of odd(y).
    """
    assert 1 <= y <= N and t >= 2
    if y % 2 or odd(y) < t:
        return ()
    D, w, H = dyadic(y), odd(y), rho_den(t)
    z = (D - 1) * w
    A = cell(N, t, y)
    if f is None:
        f = factor(w)
    out = []
    if 20*y >= N and (D*H)**2 >= N:
        out.append(1)
    if A is not None and (D*gcd(y, A - 1)*H)**2 >= N:
        out.append(2)
    if any(j >= 2 and N - y < d for _, j, d in pp(f)):
        out.append(3)
    if (D*H)**2 <= N and in_cell(N, D, z):
        dist = 2*T(t)*(D - 1)
        if ((D + 1)*(z - dist) <= (D - 1)*N or
                D*(z + dist) >= (D - 1)*N):
            out.append(4)
    return tuple(out)


def maximum_independent(N, t, mask):
    """Direct finite graph solver. Vertices are indexed by their values."""
    nb = [0] * (N + 1)
    for d in range(t, N//2 + 1):
        for x in range(d, N + 1 - d, d):
            nb[x] |= 1 << (x + d)
            nb[x+d] |= 1 << x

    @lru_cache(None)
    def solve(u):
        if not u:
            return 0
        v, deg, j = u, -1, 0
        while v:
            bit = v & -v
            k = bit.bit_length() - 1
            q = (nb[k] & u).bit_count()
            if q <= 1:
                return 1 + solve((u ^ bit) & ~nb[k])
            if q > deg:
                j, deg = k, q
            v ^= bit
        v = u ^ (1 << j)
        return max(solve(v), 1 + solve(v & ~nb[j]))

    return solve(mask)


def finite_graphs():
    """Compare two graph encodings. Also check every independent even subset."""
    ans = Counter()
    for N in range(3, 37):
        odds = [v for v in range(1, N + 1, 2)]
        evens = list(range(2, N + 1, 2))
        for t in (2, 3, 4, 5, 6, 8, 10):
            candidates = [y for y in evens if odd(y) >= t]
            free = sum(1 << y for y in evens if odd(y) < t)
            allv = (1 << (N + 1)) - 2
            H = maximum_independent(N, t, free)
            M = maximum_independent(N, t, allv)
            ans['instances'] += 1
            assert M >= len(odds) + H
            ans['max_full_gap'] = max(ans['max_full_gap'], M - len(odds) - H)
            edges = {}
            ban = {}
            for y in evens:
                by_divisors = {y + sign*d for d in range(t, odd(y)+1)
                               if d % 2 and y % d == 0 for sign in (-1, 1)}
                by_graph = {v for v in range(1, 3*N//2+1, 2) if adjacent(y, v, t)}
                assert by_graph == by_divisors
                assert bool(by_divisors) == (y in candidates)
                edges[y] = sum(1 << z for z in by_divisors)
                ban[y] = sum(1 << z for z in evens if adjacent(y, z, t))

            def visit(pool, count, neighbors, nonfree):
                ans['independent_even_subsets'] += 1
                a = nonfree - neighbors.bit_count()
                b = nonfree - (neighbors & allv).bit_count()
                ans['max_interior_deficit'] = max(ans['max_interior_deficit'], a)
                ans['max_truncated_deficit'] = max(ans['max_truncated_deficit'], b)
                best = count + len(odds) - (neighbors & allv).bit_count()
                while pool:
                    bit = pool & -pool
                    y = bit.bit_length() - 1
                    pool ^= bit
                    best = max(best, visit(pool & ~ban[y], count+1,
                                           neighbors | edges[y], nonfree + bool(edges[y])))
                return best

            assert visit(sum(1 << y for y in evens), 0, 0, 0) == M
    return dict(ans)


def marker_tests():
    """Generate *potential* incidences. Independence is checked for each tested pair."""
    hits = defaultdict(list)
    counts, examples = Counter(), {}
    t = 2
    for c in range(14, 41):
        C = 1 << c
        fac = {M: factor(M) for M in (C-1, C+1)}
        parts = set(range(3, min(C//K, 1002), 2))
        # Include powers giving restored steps even outside the short prefix.
        parts.update(d for f in fac.values() for _, _, d in pp(f) if d*K < C)
        for u in sorted(parts):
            x = C*u
            counts['centers'] += 1
            assert u*K < C and odd(x) == u
            for M, facts in fac.items():
                z = M*u
                block = {d: (p, False) for p, _, d in pp(facts)}
                if u in block:
                    p, _ = block.pop(u)
                    a = facts[p]
                    h = M//(p**a)
                    if u == p and a == 1 and h <= p+1:
                        counts['special'] += 1
                        examples.setdefault('special', [c, u, M, h])
                    else:
                        block[p**(a+1)] = (p, True)
                        counts['exchange'] += 1
                for d, (p, extra) in block.items():
                    assert z % d == 0 and d >= t
                    for y in (z-d, z+d):
                        if y < 2 or y == x or adjacent(x, y, t):
                            continue
                        D = dyadic(y)
                        assert d <= y//2 and D < C and y % d == 0
                        if extra:
                            assert D <= 1 + d//u
                        else:
                            eps, sig = M-C, (y-z)//d
                            m, k = (eps*u + sig*d)//D, y//(D*d)
                            witness = m + eps*sig*k*u
                            assert witness and witness % min(D, C//D) == 0
                            counts['second_congruence'] += 1
                        long = d*d > 100*y
                        counts['long' if long else 'short'] += 1
                        hits[y].append((x, M, d, p, extra, long))

    for y, row in hits.items():
        for hit1, hit2 in combinations(row, 2):
            x, M, d, p, extra, long = hit1
            X, J, e, q, extra2, long2 = hit2
            if (x != X and adjacent(x, X, t)) or M*odd(x) == J*odd(X):
                continue
            counts['compatible_pairs'] += 1
            if not long and not long2:
                counts['double_short'] += 1
                assert x == X and not extra and not extra2
                assert gcd(d, e) == 1 and 2*odd(x) in (d+e, abs(d-e))
                examples.setdefault('double_short', [x, y, d, e])
            if long and long2:
                assert p == q
            if (long or long2) and p == q:
                assert M == J
                if extra or extra2:
                    assert extra != extra2
                    ordinary, added = (e, d) if extra else (d, e)
                    assert added == p*ordinary
                    assert any((p+s) % (M//ordinary) == 0 for s in (-1, 1))
                    counts['mixed_same_base'] += 1
                else:
                    assert d == e == M
                    counts['fixed_payments'] += 1
                    examples.setdefault('fixed_payments', [x, X, y, M])
    return {'counts': dict(counts), 'examples': examples}


def boundary_checks():
    """Probe the exact cutoffs using structured large integers and fixed-seed tests."""
    rng = random.Random(6352026)
    count = Counter()
    witnesses = {}

    def inspect(N, t, y, f):
        if not (N//6 < y <= N) or odd(y) < t:
            return
        assert prod(k**v for k, v in f.items()) == odd(y)
        H = rho_den(t)
        A = cell(N, t, y)
        direct = [v for v in floor_div_pow2_range(2, isqrt(N)//H)
                  if in_cell(N, v, y)]
        assert direct == ([] if A is None else [A])
        hit = flags(N, t, y, f)
        count['tested'] += 1
        for i in hit:
            count['in_list_'+str(i)] += 1
            witnesses.setdefault('list_'+str(i), [N, t, y])
        if hit:
            return

        D, w, r = dyadic(y), odd(y), N-y
        assert (D*H)**2 < N and w*w > N
        levels = [(p, d) for p, _, d in pp(f) if d >= t]
        # Products of prime bases represent sums of logarithmic rates exactly.
        assert prod(p for p, _ in levels) == w//gcd(w, T(t))
        high = [(p, d) for p, d in levels if d > r]
        if r*r < N or high:
            z = y-w
            assert in_cell(N, D, z) and 3*z > N
            dist = 2*T(t)*(D-1)
            assert in_cell(N, D, z-dist) and in_cell(N, D, z+dist)
            assert w >= t and adjacent(y, z, t)
            if r*r < N:
                count['strip'] += 1
                assert A is None
            else:
                count['upper_prime'] += 1
                assert len(high) == 1 and high[0][0] == high[0][1]
            if A:
                for p, d in levels:
                    if T(t)*(A-1) % d == 0:
                        assert d <= r and (A-1) % 2 == 1 and d % (A-1)
                        count['upper_potential_prohibition'] += 1
        else:
            count['regular'] += 1
            g = gcd(y, A-1) if A else 1
            assert (D*g*H)**2 < N
            lost = [p for p, d in levels if A and T(t)*(A-1) % d == 0]
            assert prod(lost) <= g
            assert (w//gcd(w, T(t)))**2 >= (2*N)*(2**16)*T(t)**4*g*g
            if lost:
                count['regular_potential_prohibition'] += 1
        count['survive'] += 1

    # Use known odd factorizations, varying N on both sides of each cutoff.
    primes = [3, 5, 7, 11, 13, 17, 19, 23, 31, 43, 61, 73, 127,
              257, 521, 1009, 65537, 524287, 2147483647, 32416190071]
    assert all(factor(p) == {p: 1} for p in primes)
    for t in (2, 3, 4, 7, 10):
        for _ in range(5000):
            f = Counter(rng.choices(primes, k=rng.randrange(2, 11)))
            w = prod(p**a for p, a in f.items())
            D = 1 << rng.randrange(1, max(3, min(34, w.bit_length()//2)))
            y = D*w
            A = 1 << rng.randrange(1, 21)
            pmax = max(p**a for p, a in f.items())
            for r in (0, 1, 5*T(t)*D, w-1, w, w+1, pmax-1,
                      pmax, y//(A-1), isqrt(y)+1, rng.randrange(1, y+1)):
                inspect(y+r, t, y, f)

    # Targeted cases with an out-of-range prime and an eligible smaller step.
    for p in (2147483647, 32416190071):
        for D in (2, 4):
            for m in (3, 5, 7, 9, 15, 21):
                f = factor(m)
                f[p] = 1
                y = D*m*p
                for a in range(2, 8):
                    inspect(y+y//(2**a-1), 2, y, f)
    for key in ('in_list_1', 'in_list_2', 'in_list_3', 'in_list_4',
                'regular', 'strip', 'upper_prime', 'regular_potential_prohibition',
                'upper_potential_prohibition'):
        assert count[key] > 0, (key, count)
    return {'counts': dict(count), 'examples_N_t_y': witnesses}


def actual_reservations():
    """Two independent upper senders, one genuinely prohibited step in each test."""
    rows = []
    for p, sign in ((2147483647, 1), (1000000033, -1)):
        assert factor(p) == {p: 1}
        y = 6*p
        v = (2*p + sign)//5
        x = 16*v
        N = x + 1000
        z = y + sign*3
        assert dyadic(x) == 16 and z == 15*v
        assert flags(N, 2, x) == flags(N, 2, y) == ()
        assert not adjacent(x, y, 2)
        assert (N-x)**2 < N <= (N-y)**2 and N-y < p
        assert cell(N, 2, y) == 16
        assert adjacent(y, z, 2) and adjacent(x, z, 2)
        assert 15 % 3 == 0 and (y-sign*3) % 15 != 0
        rows.append(dict(N=N, owner=x, affected=y, reserved=z, sign=sign))
    return rows


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Do not disable assertions.')
    print(json.dumps({'finite': finite_graphs(), 'markers': marker_tests(),
                      'boundary': boundary_checks(), 'reserved': actual_reservations()}, indent=2, sort_keys=True))
