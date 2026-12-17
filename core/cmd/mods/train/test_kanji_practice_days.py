# kanji_practice_days（U5419）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"漢字の練習の日数の計算、切り上げ、拒否する入力、結果の型と表示を試験する"}}
import unittest

from kanji_practice_days import kanji_practice_days


class KanjiPracticeDaysTest(unittest.TestCase):
    # {"責務":{"KanjiPracticeDaysTest":"kanji_practice_days の計算結果・切り上げ・拒否する入力・表示を試験する"}}

    # 試験名: 代表的な値で練習の日数を求める
    def test_representative_values(self):
        # 2000 字を一日 50 字で練習すると 40 日
        self.assertEqual(kanji_practice_days(2000, 50), 40)
        # 10 字を一日 3 字で練習すると 3.33 日で、切り上げて 4 日
        self.assertEqual(kanji_practice_days(10, 3), 4)

    # 試験名: 最小の入力は 1 日
    def test_minimum_input_returns_one(self):
        self.assertEqual(kanji_practice_days(1, 1), 1)

    # 試験名: 漢字の数や字数が範囲外、または負の値なら ValueError
    def test_rejects_out_of_range_and_negative(self):
        with self.assertRaises(ValueError):
            kanji_practice_days(0, 10)
        with self.assertRaises(ValueError):
            kanji_practice_days(2001, 10)
        with self.assertRaises(ValueError):
            kanji_practice_days(100, 0)
        with self.assertRaises(ValueError):
            kanji_practice_days(100, 51)
        with self.assertRaises(ValueError):
            kanji_practice_days(-10, 5)

    # 試験名: 整数でない値・bool は ValueError
    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            kanji_practice_days(2.0, 10)
        with self.assertRaises(ValueError):
            kanji_practice_days(True, 10)

    # 試験名: 結果は整数で、単位（日）を付けて表示できる
    def test_result_type_and_display(self):
        result = kanji_practice_days(10, 3)
        self.assertIsInstance(result, int)
        self.assertEqual(f"{result} 日", "4 日")


if __name__ == "__main__":
    unittest.main()
