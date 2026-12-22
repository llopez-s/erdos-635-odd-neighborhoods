# Odd neighborhoods in Erdős problem 635

**Lidia López Sanz · December 2026**

[Paper, 16 pages](interior.pdf) · [LaTeX source](interior.tex) · [Finite checks](check.py) · [Recorded output](checks.json)

This is a research submission on [Erdős problem 635](https://erdosproblemaday.com/problem/635). It gives partial results. The exact unrestricted maximum and its leading excess coefficient for fixed threshold are still open here.

For a fixed integer $t\ge 2$, join two distinct positive integers if their difference is at least $t$ and divides both. Write $G_t(N)$ for the induced graph on $1,\ldots,N$. An even vertex is free if its odd part is less than $t$. Precisely these even vertices have no odd neighbor. Let $H_t(N)$ be the independence number on the free vertices. Keeping all odd vertices gives $\lceil N/2\rceil+H_t(N)$.

## What is proved

- **Without an upper cutoff on the odd neighbors**, every independent set of sufficiently large nonfree even integers has a matching into the odd integers. For infinite sets this follows from the finite result by König’s infinity lemma. For an even integer $y$ the available neighbors are $y\pm d$ for odd $d\mid y$ with $d\ge t$.
- **With both sides in the original interval**, Section 6 gives an explicit exceptional set $X_t(N)$ of $O_t(\sqrt N)$ nonfree even vertices. It is fixed before the independent set is chosen. After these deletions the same matching statement holds above a threshold depending only on $t$.
- **Localization.** In both settings, join two chosen evens if they share an odd neighbor. A connected component that contains more evens than it has odd neighbors is confined to a bounded initial interval depending only on $t$ (Theorem 3).
- **Exact shift in the reduced graph.** Let $U_t(N)=\alpha(G_t(N)-X_t(N))-\lceil N/2\rceil$. Then $U_t(N)=H_t(N)+O_t(1)$, and $U_t(2^pN)=U_t(N)+a$ for some integers $p\ge1,a\ge0$ and all sufficiently large $N$. The ratio $a/p$ is the computable rational coefficient for $H_t(N)$ identified by Soriano. The proof does not give a practical height cutoff.

Theorems 1 and 2 give intermediate bounds. Sections 7 and 8 sharpen the error and prove the matching and periodicity statements. The proof adapts [Volokitin's prime-power weights](https://github.com/jeckside/erdos-635/releases/tag/v1.0.0). It treats the loads at the two markers of an even integer jointly, then uses a second dyadic congruence, near-equality cases and the span of a connected component.

## Limits

The proof does not control every connected deficit when the upper cutoff is imposed and $X_t(N)$ is restored. That is exactly the missing step for applying these conclusions to the full finite graph. The exceptional set can contain an independent set of order $\sqrt N$. Its cardinality estimate alone cannot be absorbed into the error term.

[Lopez's conjecture](https://github.com/jmanuellb/erdos-635-lean/blob/4d13b854fa881343206737f6724e6ecfdefc695f/note/note.md) of exact equality for all parameters has a [previously published counterexample](https://github.com/wwwwwwwoooo/lopez-61-lean/releases/tag/v1.0.0). We make no claim to that counterexample. The eventual shift for the free-vertex subproblem is [Soriano's Proposition 8](https://github.com/juankysoriano/erdos-635-thresholds/blob/991006880866fde36660a009b8f895698c5cd8b5/paper/profile.tex).

## Reproduce the finite diagnostics

Run `python check.py` with assertions enabled in Python 3.10 or later. No third-party packages are needed. Compare the JSON printed to standard output to [checks.json](checks.json). The recorded run used Python 3.12.4. The PDF was built with Tectonic from `interior.tex`.

- The finite solver compares a recursive graph algorithm with enumeration of 608,392 independent even subsets across 238 pairs of parameters. It uses $3\le N\le36$ and $t\in\{2,3,4,5,6,8,10\}$. This range does not test the large published counterexample.
- The marker sweep uses $t=2$, dyadic exponents 14 through 40, a short prefix of odd parts and selected prime powers. It tests potential incidences and compatibility, including 186 pairs of short contacts and 581 pairs of the fixed-payment type. It does not encounter the mixed case on one prime base.
- The boundary checks use integer comparisons and prime-power products. They test individual cutoffs and necessary arithmetic conditions on 274,823 inputs with repetitions. Of those, 72,093 survive all four lists. The field `upper_potential_prohibition` tests divisibility conditions only. The two separate cases under `reserved` verify genuine prohibitions, one for each sign. The script does not optimize the simultaneous weight assignment.

The proofs are independent of these finite checks. OpenAI Codex (GPT-6) developed and wrote the arguments and code and performed separate adversarial reviews. No human peer review, formal verification or proof of priority is claimed.
