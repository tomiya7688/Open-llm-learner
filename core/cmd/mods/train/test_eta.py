#!/usr/bin/env python3
# 進捗の残り時間の見込み（eta_seconds）の試験。
# {"責務":{"EtaTest":"残り時間の見込みが、速さに比例し、終わりでは0になることを確かめる"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


class EtaTest(unittest.TestCase):
    def test_eta_is_proportional(self):
        self.assertEqual(trainer.eta_seconds(10.0, 5, 10), 10.0)

    def test_eta_is_zero_at_end(self):
        self.assertEqual(trainer.eta_seconds(10.0, 10, 10), 0.0)

    def test_eta_unknown_before_first_step(self):
        self.assertIsNone(trainer.eta_seconds(0.0, 0, 10))


if __name__ == "__main__":
    unittest.main()
