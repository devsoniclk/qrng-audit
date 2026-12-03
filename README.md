# qrng-audit

**Is your quantum random number generator still random today?**

Quantum RNGs are moving into HSMs, phones, satellites and key-management systems. Their physics is strong, but their electronics can fail quietly: a stuck bit, detector bias, or correlation from a saturated ADC. `qrng-audit` is a dependency-free health check you can run in CI, at boot or on a schedule.

```bash
pip install git+https://github.com/devsoniclk/qrng-audit
head -c 100000 /dev/urandom > sample.bin
qrng-audit sample.bin --min-entropy 7.0
```

```
PASS  monobit              p=0.6939   n=800000 S=-352
PASS  block_frequency      p=0.7919   M=128 N=6250
PASS  runs                 p=0.6921   runs=400177
PASS  byte_chi_square      p=0.4171   chi2=259.1 df=255
PASS  serial_correlation   p=0.5337   r=-0.00197
PASS  min_entropy(MCV)     7.649 bits/byte (need 7.0)
```

## What it runs

* **NIST SP 800-22** monobit, block frequency and runs tests (α = 0.01)
* byte-level χ² goodness of fit, lag-1 serial correlation
* **NIST SP 800-90B** most-common-value min-entropy estimate (conservative)

Exit code 1 on any failure, `--format json` for monitoring, `-` reads stdin. Feed it raw output before any conditioning or whitening if you want to see hardware faults.

**Limits:** passing is necessary, not sufficient. These tests cannot prove randomness or quantum origin, and a fixed α means ~1% of healthy runs will fail one test by chance, so re-test before alarming. For certification use the full SP 800-90B suite and your lab's accredited process.

Zero dependencies, Python 3.9+. MIT.
