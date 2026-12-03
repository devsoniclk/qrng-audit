import math, os, random, unittest
from qrng_audit.stats import igamc
from qrng_audit.tests_ import mcv_min_entropy, run_all, monobit, runs


class T(unittest.TestCase):
    def test_igamc_known(self):
        self.assertAlmostEqual(igamc(1, 2), math.exp(-2), places=12)       # Q(1,x)=e^-x
        self.assertAlmostEqual(igamc(0.5, 1), math.erfc(1), places=10)    # Q(1/2,x)=erfc(sqrt x)
        self.assertAlmostEqual(igamc(3, 0.5), math.exp(-0.5) * (1 + 0.5 + 0.125), places=12)

    def test_nist_monobit_vector(self):
        # SP 800-22 2.1.8 example: epsilon = 1011010101 -> p = 0.527089
        n, s = 10, sum(2 * int(c) - 1 for c in "1011010101")
        self.assertAlmostEqual(math.erfc(abs(s) / math.sqrt(n) / math.sqrt(2)), 0.527089, places=5)

    def test_good_source_passes(self):
        rng = random.Random(1234)
        data = bytes(rng.getrandbits(8) for _ in range(20000))
        self.assertTrue(all(r.passed for r in run_all(data)), [r for r in run_all(data) if not r.passed])
        self.assertGreater(mcv_min_entropy(data), 7.0)

    def test_biased_source_fails(self):
        rng = random.Random(7)
        data = bytes((rng.getrandbits(8) | 0x01) for _ in range(20000))  # LSB stuck at 1
        self.assertFalse(monobit(data).passed)

    def test_constant_fails(self):
        data = b"\xaa" * 5000
        self.assertFalse(all(r.passed for r in run_all(data)))
        self.assertLess(mcv_min_entropy(data), 0.01)

    def test_os_entropy(self):
        self.assertGreater(mcv_min_entropy(os.urandom(50000)), 7.3)

    def test_too_short(self):
        with self.assertRaises(ValueError): run_all(b"x" * 10)


if __name__ == "__main__":
    unittest.main()
