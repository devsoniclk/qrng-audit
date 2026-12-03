"""Test battery. Statistical tests follow NIST SP 800-22 rev1a definitions (monobit,
block frequency, runs) plus a byte chi-square and serial correlation. The entropy
estimate is the SP 800-90B 'most common value' estimator on 8-bit samples.
Passing these does NOT prove randomness; failing them is strong evidence of a fault."""
from __future__ import annotations
import math
from dataclasses import dataclass
from typing import List

ALPHA = 0.01


@dataclass
class TestResult:
    name: str
    p_value: float | None
    passed: bool
    detail: str


def bits(data: bytes):
    for byte in data:
        for k in range(7, -1, -1):
            yield (byte >> k) & 1


def monobit(data: bytes) -> TestResult:
    n = len(data) * 8
    s = sum(2 * b - 1 for b in bits(data))
    p = math.erfc(abs(s) / math.sqrt(n) / math.sqrt(2))
    return TestResult("monobit", p, p >= ALPHA, f"n={n} S={s}")


def block_frequency(data: bytes, m: int = 128) -> TestResult:
    from .stats import igamc
    b = list(bits(data)); N = len(b) // m
    if N < 1:
        return TestResult("block_frequency", None, False, "not enough data")
    chi = 4 * m * sum((sum(b[i * m:(i + 1) * m]) / m - 0.5) ** 2 for i in range(N))
    p = igamc(N / 2, chi / 2)
    return TestResult("block_frequency", p, p >= ALPHA, f"M={m} N={N}")


def runs(data: bytes) -> TestResult:
    b = list(bits(data)); n = len(b); pi = sum(b) / n
    if abs(pi - 0.5) >= 2 / math.sqrt(n):
        return TestResult("runs", 0.0, False, f"prerequisite failed, ones ratio {pi:.4f}")
    v = 1 + sum(1 for i in range(n - 1) if b[i] != b[i + 1])
    p = math.erfc(abs(v - 2 * n * pi * (1 - pi)) / (2 * math.sqrt(2 * n) * pi * (1 - pi)))
    return TestResult("runs", p, p >= ALPHA, f"runs={v}")


def byte_chi_square(data: bytes) -> TestResult:
    from .stats import igamc
    n = len(data); exp = n / 256; cnt = [0] * 256
    for x in data:
        cnt[x] += 1
    chi = sum((c - exp) ** 2 / exp for c in cnt)
    p = igamc(255 / 2, chi / 2)
    return TestResult("byte_chi_square", p, p >= ALPHA, f"chi2={chi:.1f} df=255")


def serial_correlation(data: bytes) -> TestResult:
    n = len(data)
    xs = list(data); mean = sum(xs) / n
    var = sum((x - mean) ** 2 for x in xs)
    if var == 0:
        return TestResult("serial_correlation", 0.0, False, "constant output")
    r = sum((xs[i] - mean) * (xs[(i + 1) % n] - mean) for i in range(n)) / var
    z = abs(r) * math.sqrt(n)  # approx N(0,1) under independence
    p = math.erfc(z / math.sqrt(2))
    return TestResult("serial_correlation", p, p >= ALPHA, f"r={r:.5f}")


def mcv_min_entropy(data: bytes) -> float:
    """SP 800-90B 6.3.1 most-common-value estimate, bits per 8-bit sample (0..8)."""
    L = len(data); cnt = [0] * 256
    for x in data:
        cnt[x] += 1
    ph = max(cnt) / L
    pu = min(1.0, ph + 2.576 * math.sqrt(ph * (1 - ph) / (L - 1)))
    return -math.log2(pu)


def run_all(data: bytes) -> List[TestResult]:
    if len(data) < 1250:
        raise ValueError("need at least 1250 bytes (10,000 bits)")
    return [monobit(data), block_frequency(data), runs(data), byte_chi_square(data), serial_correlation(data)]
