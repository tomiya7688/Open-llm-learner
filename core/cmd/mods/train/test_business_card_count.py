# business_card_count（U5217）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"名刺の印刷枚数の計算、拒否する入力、表示の形を試験する"}}
import unittest

from business_card_count import business_card_count, business_card_count_text


class BusinessCardCountTest(unittest.TestCase):
    # {"責務":{"BusinessCardCountTest":"business_card_count と business_card_count_text の動作を試験する"}}

    # 試験名: 人数と枚数と予備の割合から、百枚単位に切り上げる
    def test_adds_spare_and_rounds_up_to_hundreds(self):
        # 20 人 × 20 枚 = 400 枚、予備 10 パーセント で 440 枚、百枚単位で 500 枚
        self.assertEqual(business_card_count(20, 20, 0.1), 500)
        # 基本 500 枚と予備 0 なら、ちょうど 500 枚
        self.assertEqual(business_card_count(25, 20, 0), 500)
        # 基本 100 枚に予備 0.5 を掛けて 150 枚、切り上げて 200 枚
        self.assertEqual(business_card_count(10, 10, 0.5), 200)

    # 試験名: 人数が 0 の時は 0 枚になる
    def test_zero_people_returns_zero(self):
        self.assertEqual(business_card_count(0, 30, 0.2), 0)

    # 試験名: 負の値や範囲外の入力は拒否する
    def test_rejects_negative_or_out_of_range(self):
        with self.assertRaises(ValueError):
            business_card_count(-1, 10, 0.1)
        with self.assertRaises(ValueError):
            business_card_count(10, -5, 0.1)
        # 予備の割合が 0 から 1 の範囲外なら拒否する
        with self.assertRaises(ValueError):
            business_card_count(10, 10, 1.5)
        with self.assertRaises(ValueError):
            business_card_count(10, 10, -0.1)

    # 試験名: 型が不正な入力は拒否する
    def test_rejects_wrong_type(self):
        with self.assertRaises(ValueError):
            business_card_count(10.5, 10, 0.1)
        with self.assertRaises(ValueError):
            business_card_count(10, 10, "0.1")
        with self.assertRaises(ValueError):
            business_card_count(True, 10, 0.1)
        with self.assertRaises(ValueError):
            business_card_count(10, 10, float("nan"))

    # 試験名: 結果の単位（枚）と表示の形を確かめる
    def test_text_shows_unit(self):
        self.assertEqual(business_card_count_text(500), "500枚")


if __name__ == "__main__":
    unittest.main()
