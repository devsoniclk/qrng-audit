"""Special functions (pure Python): regularised upper incomplete gamma Q(a, x)."""
from __future__ import annotations
import math


def igamc(a: float, x: float) -> float:
    if x < 0 or a <= 0:
        raise ValueError("igamc domain")
    if x == 0:
        return 1.0
    if x < a + 1:  # series for P, return 1-P
        term = s = 1.0 / a
        ap = a
        for _ in range(10000):
            ap += 1; term *= x / ap; s += term
            if abs(term) < abs(s) * 1e-15:
                break
        return max(0.0, 1.0 - s * math.exp(-x + a * math.log(x) - math.lgamma(a)))
    b = x + 1 - a; c = 1e300; d = 1 / b; h = d  # Lentz continued fraction for Q
    for i in range(1, 10000):
        an = -i * (i - a); b += 2
        d = an * d + b; d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c; c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d; delta = d * c; h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return min(1.0, math.exp(-x + a * math.log(x) - math.lgamma(a)) * h)
