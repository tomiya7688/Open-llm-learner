"""fit_batch_size の試験です。正常系・境界・型と値のエラーを確かめます。"""

import unittest

from batch_size_fit import fit_batch_size


class FitBatchSizeTest(unittest.TestCase):
    # {"責務": "fit_batch_size の正常系・境界・エラーを確かめる", "処理": "各テストで入力と戻り値、または例外を比べる", "引数": "なし（unittest が呼び出す）", "戻り値": "なし", "エラー": "期待と異なれば unittest の失敗になる", "補足": "余裕は既定の 0 と明示の値の両方を扱う"}

    # 正常系: 余裕が無い場合は空きを一件あたりで割った商になる
    def test_basic_division_without_reserve(self):
        self.assertEqual(fit_batch_size(1000, 100), 10)

    # 正常系: 余裕を引いてから割る
    def test_reserve_is_subtracted_before_division(self):
        self.assertEqual(fit_batch_size(1000, 100, 300), 7)

    # 正常系: 小数は切り捨てる
    def test_fraction_is_floored(self):
        self.assertEqual(fit_batch_size(1050, 100), 10)

    # 境界: 空きが余裕と同じなら 0
    def test_free_equal_to_reserve_gives_zero(self):
        self.assertEqual(fit_batch_size(500, 100, 500), 0)

    # 境界: 空きが余裕より少なくても 0（負にならない）
    def test_free_less_than_reserve_gives_zero(self):
        self.assertEqual(fit_batch_size(100, 10, 500), 0)

    # 境界: 空きが 0 なら 0
    def test_zero_free_gives_zero(self):
        self.assertEqual(fit_batch_size(0, 1), 0)

    # 境界: 一件あたり 1 バイトで余裕 0 なら空きそのもの
    def test_one_byte_per_sample_returns_free(self):
        self.assertEqual(fit_batch_size(37, 1), 37)

    # 正常系: 余裕を明示せず既定値を使うと、空き全体で割る
    def test_default_reserve_is_zero(self):
        self.assertEqual(fit_batch_size(250, 50), fit_batch_size(250, 50, 0))

    # エラー: 型が int でなければ TypeError（float と str を含む）
    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            fit_batch_size(1.5, 10)
        with self.assertRaises(TypeError):
            fit_batch_size(100, "10")
        with self.assertRaises(TypeError):
            fit_batch_size(100, 10, None)

    # エラー: bool は数値として扱わず TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            fit_batch_size(True, 10)

    # エラー: 負の空きは ValueError
    def test_negative_free_raises_value_error(self):
        with self.assertRaises(ValueError):
            fit_batch_size(-1, 10)

    # エラー: 一件あたり 0 以下は ValueError
    def test_non_positive_bytes_per_sample_raises_value_error(self):
        with self.assertRaises(ValueError):
            fit_batch_size(100, 0)
        with self.assertRaises(ValueError):
            fit_batch_size(100, -5)

    # エラー: 負の余裕は ValueError
    def test_negative_reserve_raises_value_error(self):
        with self.assertRaises(ValueError):
            fit_batch_size(100, 10, -1)


if __name__ == "__main__":
    unittest.main()
