"""
Unit test kode klasifikasi kesehatan, Jenks Natural Breaks, dan pembaruan bulanan
menggunakan array sintetis di memori (KHUSUS di folder tests/ sesuai OVERRIDE DATA #1).
"""
import os
import sys
import unittest
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts")))
from common import load_config
from importlib import import_module


class TestBulananKesehatan(unittest.TestCase):
    def test_classify_month_and_trend_downgrade(self):
        cfg = load_config()
        mod = import_module("08_kesehatan_dan_indikator")
        mask = np.array([[1, 1, 1, 0]], dtype=np.uint8)
        prev = np.array([[0.70, 0.50, 0.30, 0.80]], dtype=np.float32)
        # Piksel 0: 0.65 (Sehat, turun -0.05 -> tetap Sehat)
        # Piksel 1: 0.56 (Sehat by NDVI, tapi turun -0.09 vs prev=0.65 -> diuji di bawah)
        curr = np.array([[0.65, 0.40, 0.25, 0.80]], dtype=np.float32)
        # Piksel 1: prev=0.50, curr=0.40 -> delta=-0.10 <= -0.08 -> Waspada (2) turun ke Kritis (1)
        cls = mod.classify_month(curr, prev, mask, cfg)
        self.assertEqual(int(cls[0, 0]), 3)  # Sehat
        self.assertEqual(int(cls[0, 1]), 1)  # Downgraded Waspada -> Kritis
        self.assertEqual(int(cls[0, 2]), 1)  # Kritis
        self.assertEqual(int(cls[0, 3]), 0)  # Luar masker

    def test_jenks_breaks_monotonic(self):
        mod = import_module("08_kesehatan_dan_indikator")
        vals = [5.0, 12.0, 18.0, 42.0, 48.0, 65.0, 72.0, 88.0, 95.0]
        breaks = mod.jenks_breaks(vals, 5)
        self.assertEqual(len(breaks), 6)
        for i in range(5):
            self.assertLessEqual(breaks[i], breaks[i + 1])


if __name__ == "__main__":
    unittest.main()
