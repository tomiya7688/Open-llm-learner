# nengajo_count（U5421）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"年賀状の枚数の計算と、拒否する入力を試験する"}}
import unittest

from nengajo_count import nengajo_count


class NengajoCountTest(unittest.TestCase):
    # {"責務":{"NengajoCountTest":"nengajo_count の枚数、範囲外の拒否、結果の単位と表示を試験する"}}

    # 試験名: 枚数 = 親戚 + 友人 + 予備（予備は合計の 10 パーセントの切り上げ）
    def test_typical_values(self):
        # 合計 30 → 予備 3 → 33 枚
        self.assertEqual(nengajo_count(10, 20)["count"], 33)
        # 合計 1 → 予備は切り上げて 1 → 2 枚
        self.assertEqual(nengajo_count(1, 0)["count"], 2)
        # 合計 0 → 0 枚
        self.assertEqual(nengajo_count(0, 0)["count"], 0)
        # 合計 10 → 予備 1 → 11 枚、合計 11 → 予備 2 → 13 枚
        self.assertEqual(nengajo_count(10, 0)["count"], 11)
        self.assertEqual(nengajo_count(5, 6)["count"], 13)

    # 試験名: 範囲の上限（各 500）でも計算できる
    def test_upper_bound(self):
        self.assertEqual(nengajo_count(500, 500)["count"], 1100)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            nengajo_count(-1, 0)
        with self.assertRaises(ValueError):
            nengajo_count(0, -1)
        with self.assertRaises(ValueError):
            nengajo_count(501, 0)
        with self.assertRaises(ValueError):
            nengajo_count(0, 501)

    # 試験名: 整数でない入力（bool、小数、文字列）も ValueError
    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            nengajo_count(True, 0)
        with self.assertRaises(ValueError):
            nengajo_count(1.5, 0)
        with self.assertRaises(ValueError):
            nengajo_count("3", 0)

    # 試験名: 結果の単位（枚）と表示の形
    def test_unit_and_text(self):
        result = nengajo_count(10, 20)
        self.assertEqual(result["unit"], "枚")
        self.assertIsInstance(result["count"], int)
        self.assertEqual(result["text"], "年賀状は 33 枚です")


if __name__ == "__main__":
    unittest.main()
