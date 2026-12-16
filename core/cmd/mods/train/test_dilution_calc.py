#!/usr/bin/env python3
# 希釈の計算（dilution_calc）の試験。
# {"責務":{"DilutionCalcTest":"dilution_amount が原液と水の量を正しく求め、目標が原液を超える入力を例外にすることを確かめる"},
#  "処理":["原液と水の量を確かめる","目標が原液を超えたら例外にすることを確かめる","正でない入力を例外にすることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dilution_calc  # noqa: E402


class DilutionCalcTest(unittest.TestCase):
    # {"責務":{"DilutionCalcTest":"希釈の計算の試験"},"処理":["原液と水の量を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_目標の濃度が元の濃度を超えたら例外にする(self):
        # {"責務":{"test_目標の濃度が元の濃度を超えたら例外にする":"目標が原液を超えると ValueError になり、等しい場合と薄める場合は量を返すことを確かめる"},"処理":["目標が原液より濃い入力を与える","目標が原液以下の入力を与える"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            dilution_calc.dilution_amount(10, 12, 500)
        # 原液 10、目標 5、全体 500 なら、原液 250、水 250
        result = dilution_calc.dilution_amount(10, 5, 500)
        self.assertAlmostEqual(result["原液"], 250.0)
        self.assertAlmostEqual(result["水"], 250.0)
        # 目標と原液が同じなら、全部が原液
        same = dilution_calc.dilution_amount(10, 10, 500)
        self.assertAlmostEqual(same["原液"], 500.0)
        self.assertAlmostEqual(same["水"], 0.0)

    def test_正でない入力は例外にする(self):
        # {"責務":{"test_正でない入力は例外にする":"零・負・数でない入力が ValueError になることを確かめる"},"処理":["不正な入力を与える"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            dilution_calc.dilution_amount(0, 5, 500)
        with self.assertRaises(ValueError):
            dilution_calc.dilution_amount(10, -1, 500)
        with self.assertRaises(ValueError):
            dilution_calc.dilution_amount(10, 5, "500")
        with self.assertRaises(ValueError):
            dilution_calc.dilution_amount(10, 5, True)


if __name__ == "__main__":
    unittest.main()
