#!/usr/bin/env python3
# チェックポイントの容量見積もり（H03）の試験。0 件・通常・境界・不正入力を確かめる。
# {"責務":{"module":"estimate_budget の合計バイト・GB の換算と、不正な引数の拒否を確かめる"},
#  "処理":["世代数 0 と 1 件の大きさ 0 の境界を確かめる","通常の値の掛け算と GB 換算を確かめる","bool・float・文字列・負の値を ValueError にすることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","外部":"外部へ接続しない"}}
import sys
import unittest
from pathlib import Path

# 同じフォルダの関数を読む（どのフォルダから実行しても動くように）
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checkpoint_budget_estimate import BYTES_PER_GB, estimate_budget  # noqa: E402


# {"責務":{"EstimateBudgetTest":"estimate_budget の 0 件・通常・境界・不正入力の試験"},
#  "処理":["各試験で estimate_budget の戻り値または例外を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
class EstimateBudgetTest(unittest.TestCase):
    # 0 件（保存しない設定）の時、合計は 0 になる
    def test_zero_count_gives_zero(self):
        got = estimate_budget(0, 10**9)
        self.assertEqual(got["total_bytes"], 0)
        self.assertEqual(got["total_gb"], 0.0)

    # 1 件の大きさが 0 の時も、合計は 0 になる
    def test_zero_size_gives_zero(self):
        got = estimate_budget(5, 0)
        self.assertEqual(got["total_bytes"], 0)
        self.assertEqual(got["total_gb"], 0.0)

    # 通常の値。バイトは掛け算、GB は 10 の 9 乗で割った値になる
    def test_normal_values(self):
        got = estimate_budget(3, 2 * BYTES_PER_GB)
        self.assertEqual(got["total_bytes"], 6 * BYTES_PER_GB)
        self.assertAlmostEqual(got["total_gb"], 6.0)

    # 戻り値はちょうど total_bytes と total_gb の 2 キーを持つ
    def test_result_keys(self):
        got = estimate_budget(1, 1)
        self.assertEqual(set(got.keys()), {"total_bytes", "total_gb"})

    # 1 GB に満たない値は小数の GB で返る
    def test_fractional_gb(self):
        got = estimate_budget(1, 500_000_000)
        self.assertAlmostEqual(got["total_gb"], 0.5)

    # 大きな整数でも桁あふれせず、正確なバイト数になる
    def test_large_values_exact(self):
        big = 10**30
        got = estimate_budget(10**6, big)
        self.assertEqual(got["total_bytes"], 10**36)

    # 1 件の大きさが 1 バイトの境界
    def test_one_byte_boundary(self):
        got = estimate_budget(1, 1)
        self.assertEqual(got["total_bytes"], 1)
        self.assertAlmostEqual(got["total_gb"], 1 / BYTES_PER_GB)

    # 不正入力: bool は int の部類だが、件数・容量としては拒否する
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):
            estimate_budget(True, 1)
        with self.assertRaises(ValueError):
            estimate_budget(1, False)

    # 不正入力: float は int でないので拒否する
    def test_float_rejected(self):
        with self.assertRaises(ValueError):
            estimate_budget(1.0, 1)
        with self.assertRaises(ValueError):
            estimate_budget(1, 2.5)

    # 不正入力: 文字列・None は拒否する
    def test_non_int_rejected(self):
        with self.assertRaises(ValueError):
            estimate_budget("3", 1)
        with self.assertRaises(ValueError):
            estimate_budget(1, None)

    # 不正入力: 負の値は拒否する（境界の -1 を含む）
    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            estimate_budget(-1, 1)
        with self.assertRaises(ValueError):
            estimate_budget(1, -1)


if __name__ == "__main__":
    unittest.main()
