# golf_handicap_index（U5410）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ゴルフのハンディキャップ指数の計算、範囲外の拒否、結果の型と表示を試験する"}}
import unittest

from golf_handicap_index import golf_handicap_index


class GolfHandicapIndexTest(unittest.TestCase):
    # {"責務":{"GolfHandicapIndexTest":"golf_handicap_index の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値で指数が小数第一位に四捨五入される
    def test_representative_values(self):
        self.assertEqual(golf_handicap_index(90, 72.0, 113)["値"], 18.0)
        self.assertEqual(golf_handicap_index(85, 71.5, 125)["値"], 12.2)  # 13.5 × 113 ÷ 125 = 12.204…
        self.assertEqual(golf_handicap_index(72, 72.0, 113)["値"], 0.0)
        self.assertEqual(golf_handicap_index(200, 50.0, 55)["値"], 308.2)  # 150 × 113 ÷ 55 = 308.18…

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            golf_handicap_index(-90, 72.0, 113)
        with self.assertRaises(ValueError):
            golf_handicap_index(39, 72.0, 113)
        with self.assertRaises(ValueError):
            golf_handicap_index(201, 72.0, 113)
        with self.assertRaises(ValueError):
            golf_handicap_index(90, 49.9, 113)
        with self.assertRaises(ValueError):
            golf_handicap_index(90, 80.1, 113)
        with self.assertRaises(ValueError):
            golf_handicap_index(90, 72.0, 54)
        with self.assertRaises(ValueError):
            golf_handicap_index(90, 72.0, 156)
        with self.assertRaises(ValueError):
            golf_handicap_index(True, 72.0, 113)

    # 試験名: 結果の型と表示の形（指数）を確かめる
    def test_result_type_and_display(self):
        result = golf_handicap_index(90, 72.0, 113)
        self.assertIsInstance(result["値"], float)
        self.assertEqual(result["表示"], "18.0 指数")
        self.assertEqual(golf_handicap_index(72, 72.0, 113)["表示"], "0.0 指数")


if __name__ == "__main__":
    unittest.main()
