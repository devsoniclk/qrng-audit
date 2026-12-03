from __future__ import annotations
import argparse, json, sys
from . import __version__
from .tests_ import mcv_min_entropy, run_all


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qrng-audit", description="Health tests and min-entropy estimate for (quantum) RNG output.")
    ap.add_argument("file", help="raw binary output, or - for stdin")
    ap.add_argument("--min-entropy", type=float, default=7.0, help="required bits per byte (default 7.0)")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    data = sys.stdin.buffer.read() if a.file == "-" else open(a.file, "rb").read()
    res = run_all(data); h = mcv_min_entropy(data)
    ok = all(r.passed for r in res) and h >= a.min_entropy
    if a.format == "json":
        print(json.dumps({"bytes": len(data), "min_entropy_bits_per_byte": h, "pass": ok,
                          "tests": [r.__dict__ for r in res]}, indent=2))
    else:
        for r in res:
            p = "-" if r.p_value is None else f"{r.p_value:.4f}"
            print(f"{'PASS' if r.passed else 'FAIL'}  {r.name:20} p={p:8} {r.detail}")
        print(f"{'PASS' if h >= a.min_entropy else 'FAIL'}  {'min_entropy(MCV)':20} {h:.3f} bits/byte (need {a.min_entropy})")
        print("\nOVERALL:", "PASS" if ok else "FAIL", "| passing is necessary, not sufficient, evidence of randomness")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
