"""Small synthetic fixtures for the early-window PGA audit."""

import unittest
from unittest.mock import patch

import pandas as pd

from work.scripts import audit_early_window_peak_capture as audit


class PeakCaptureTests(unittest.TestCase):
    def test_filtering_and_inclusive_thresholds(self):
        # Only the first four rows are valid. Their amplitude ratios are 0, 0.5, 0.8 and 1.
        fixture = pd.DataFrame({
            "target_pga": [1, 10, 100, 1000, 0, 5, 5, 5],
            "target_log10_pga": [0, 1, 2, 3, 0, 0.7, None, 0.7],
            "h_early_absmax": [0, 5, 80, 1000, 2, -1, 3, None],
        })
        with patch.object(audit.pd, "read_csv", return_value=fixture) as read:
            row = audit.row("knet", 3)
        read.assert_called_once_with("work/ground_motion_baseline_multi_3s/knet_test_features.csv")
        self.assertEqual(row["n"], 4)
        self.assertAlmostEqual(row["ratio_median"], 0.65)
        self.assertAlmostEqual(row["ratio_q75"], 0.85)
        self.assertAlmostEqual(row["ratio_q90"], 0.94)
        self.assertEqual(row["frac_ratio_ge_0p5"], 0.75)
        self.assertEqual(row["frac_ratio_ge_0p8"], 0.5)
        self.assertEqual(row["frac_ratio_ge_1p0"], 0.25)
        self.assertAlmostEqual(row["spearman_h_absmax_log10_pga"], 1)

    def test_reverse_order_is_preserved(self):
        fixture = pd.DataFrame({
            "target_pga": [1, 10, 100],
            "target_log10_pga": [0, 1, 2],
            "h_early_absmax": [3, 2, 1],
        })
        with patch.object(audit.pd, "read_csv", return_value=fixture):
            row = audit.row("knet", 1)
        self.assertAlmostEqual(row["spearman_h_absmax_log10_pga"], -1)
