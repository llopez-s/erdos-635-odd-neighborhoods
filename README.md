# Odd neighborhoods in Erdős problem 635

**Lidia López Sanz · December 2026**

Two research notes provide partial results on [Erdős problem 635](https://erdosproblemaday.com/problem/635). **The exact unrestricted maximum and its leading excess coefficient for fixed threshold are still open here.**

For fixed integer $t\ge2$, join two distinct positive integers if their difference is at least $t$ and divides both. Write $G_t(N)$ for the induced graph on $1,\ldots,N$. An even vertex is free if its odd part is less than $t$: precisely these even vertices have no odd neighbor. Let $H_t(N)$ be the independence number on the free vertices. Keeping all odd vertices gives $\lceil N/2\rceil+H_t(N)$.

## Near-optimal sets in the full interval

[Paper, 5 pages](stability.pdf) · [LaTeX source](stability.tex) · [Finite checks](check_stability.py) · [Recorded output](stability-checks.json)

Studies near-optimal sets in the full graph, including exchange bounds, exact quasipolynomial search size and asymptotic counting of maximum sets. Counting the sets does not determine the maximum size. [Precise statements and diagnostics](RESEARCH-NOTES.md#near-optimal-sets-in-the-full-interval).

## Odd neighborhoods and sparse deletions

[Paper, 16 pages](interior.pdf) · [LaTeX source](interior.tex) · [Finite checks](check.py) · [Recorded output](checks.json)

Matching and component localization results; with a finite upper cutoff, an explicit exceptional set of $O_t(\sqrt N)$ nonfree even vertices is deleted before the matching argument. The exact shift applies to the reduced graph, not the full finite graph. [Precise statements and limits](RESEARCH-NOTES.md#odd-neighborhoods-and-sparse-deletions).

## Reproduce the checks

Python 3.10+ with assertions enabled and no third-party packages for the 16-page paper checks. Run from the repository root:

```sh
python check_stability.py
python check.py
```

Compare stdout to the linked JSON files. The recorded run of `check.py` used Python 3.12.4. The interior PDF was built with Tectonic from `interior.tex`. The proofs are independent of these finite checks; the checks do not test asymptotic constants.

## Research notes and provenance

[Full research notes](RESEARCH-NOTES.md) preserve the original README verbatim: precise bounds, hypotheses, limitations, earlier results and credits, and finite diagnostic details. OpenAI Codex (GPT-6) developed and wrote the arguments and code and performed separate adversarial reviews. No human peer review, formal verification or proof of priority is claimed.
