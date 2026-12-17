# lens_replace_date（U5518）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"交換の日付の計算、範囲外や不正な入力の拒否、結果の型と表示を試験する"}}
import unittest

from lens_replace_date import lens_replace_date


class LensReplaceDateTest(unittest.TestCase):
    # {"責務":{"LensReplaceDateTest":"lens_replace_date の計算結果と拒否する入力を試験する"}}

    # 試験名: 交換の日付 = 開封の日付 + 日数を代表的な値で確かめる
    def test_representative_values(self):
        # 同じ月の中で 14 日足す
        self.assertEqual(lens_replace_date("2026-03-01", 14), "2026-03-15")
        # 月末をまたぐ（1 月 25 日 + 10 日 = 2 月 4 日）
        self.assertEqual(lens_replace_date("2026-01-25", 10), "2026-02-04")
        # 年をまたぐ（12 月 20 日 + 30 日 = 翌年 1 月 19 日）
        self.assertEqual(lens_replace_date("2026-12-20", 30), "2027-01-19")
        # 日数の上限 365 日（閏年でない年の翌年の同じ日）
        self.assertEqual(lens_replace_date("2026-12-17", 365), "2027-12-17")

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        # 日数が 0 や負の値の時は拒否する
        with self.assertRaises(ValueError):
            lens_replace_date("2026-03-01", 0)
        with self.assertRaises(ValueError):
            lens_replace_date("2026-03-01", -7)
        # 日数が 366 以上の時は拒否する
        with self.assertRaises(ValueError):
            lens_replace_date("2026-03-01", 366)
        # 日数が整数でない値と bool は拒否する
        with self.assertRaises(ValueError):
            lens_replace_date("2026-03-01", 14.0)
        with self.assertRaises(ValueError):
            lens_replace_date("2026-03-01", True)
        # 日付の形式が不正、または存在しない日付は拒否する
        with self.assertRaises(ValueError):
            lens_replace_date("2026/03/01", 14)
        with self.assertRaises(ValueError):
            lens_replace_date("2026-02-30", 14)

    # 試験名: 結果は YYYY-MM-DD の文字列
    def test_result_is_iso_date_string(self):
        result = lens_replace_date("2026-03-01", 14)
        # 結果の型は str
        self.assertIsInstance(result, str)
        # 表示の形は YYYY-MM-DD（ゼロ埋めを含む）
        self.assertEqual(result, "2026-03-15")
        self.assertEqual(len(result), 10)


if __name__ == "__main__":
    unittest.main()
