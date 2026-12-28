"""A limit with a promise. Learn-then-Test (Angelopoulos et al. 2021, MIT code; also in MAPIE, BSD): walk from the strictest limit to looser ones and
stop at the first one we can no longer prove. For new pages like the practice pages, at most `target` of accepted values are wrong, with 95% certainty."""
import math, sys; sys.path.insert(0, ".")
import numpy as np
def upper(wrong, n, delta=.05):
    """Largest true error rate still consistent with what was seen (exact binomial)."""
    if n == 0: return 1.0
    lo, hi = wrong / n, 1.0
    for _ in range(50):
        m = (lo + hi) / 2; c = sum(math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(max(m, 1e-300)) + (n - k) * math.log(max(1 - m, 1e-300))) for k in range(wrong + 1)); lo, hi = (m, hi) if c > delta else (lo, m)
    return hi
def proven_limit(p, y, target=.01, delta=.05, grid=None):
    """p: held-out scores, y: 1 when right. Limits are tried in a fixed order set before looking, so no extra correction is needed."""
    best = 1.01
    for l in (grid if grid is not None else [.9995, .999, .998, .997, .996, .995, .993, .99, .985, .98, .975, .97, .96, .95, .93, .9, .85, .8, .7, .6, .5]):
        a = p >= l; n = int(a.sum())
        if n < 6.3 / target: continue    # fewer than this could not prove the promise even with 2 wrong; decided by counts, never by the answers
        if upper(int((1 - y[a]).sum()), n, delta) > target: break
        best = l
    return best
