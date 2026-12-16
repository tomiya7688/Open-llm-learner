# stair_riser（U5218）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"階段の蹴上げと踏面の計算、範囲の確かめ、拒否する入力、表示の形を試験する"}}
import unittest

from stair_riser import stair_riser, stair_riser_text


class StairRiserTest(unittest.TestCase):
    # {"責務":{"StairRiserTest":"stair_riser と stair_riser_text の動作を試験する"}}

    # 試験名: 蹴上げは高さを段数で割り、踏面と合わせた和が範囲に入る
    def test_riser_is_height_divided_by_steps(self):
        # 3600 ミリメートルを 20 段で割ると 180 ミリメートル。踏面 300 と合わせて 480 で範囲内
        self.assertEqual(stair_riser(3600, 20), (180.0, 300))
        # 割り切れない時は小数第一位に丸める（2700 / 16 = 168.75 → 168.8）
        riser, tread = stair_riser(2700, 16)
        self.assertEqual(riser, 168.8)
        self.assertEqual(tread, 300)

    # 試験名: 踏面を指定した時は、その踏面で範囲を確かめる
    def test_custom_tread_is_used_in_range_check(self):
        # 蹴上げ 180 と踏面 250 の和 430 は範囲外なので拒否する
        with self.assertRaises(ValueError):
            stair_riser(3600, 20, 250)
        # 蹴上げ 180 と踏面 270 の和 450 は範囲の下端なので許す
        self.assertEqual(stair_riser(3600, 20, 270), (180.0, 270))

    # 試験名: 蹴上げと踏面の和が範囲外なら拒否する
    def test_rejects_sum_out_of_range(self):
        # 高さが極端に大きく、和が 650 を超える
        with self.assertRaises(ValueError):
            stair_riser(8000, 10)

    # 試験名: 負の値や範囲外の入力は拒否する
    def test_rejects_negative_or_out_of_range(self):
        with self.assertRaises(ValueError):
            stair_riser(-3600, 20)
        with self.assertRaises(ValueError):
            stair_riser(3600, 0)
        with self.assertRaises(ValueError):
            stair_riser(3600, 20, 0)

    # 試験名: 型が不正な入力は拒否する
    def test_rejects_wrong_type(self):
        with self.assertRaises(ValueError):
            stair_riser("3600", 20)
        with self.assertRaises(ValueError):
            stair_riser(3600, 20.5)
        with self.assertRaises(ValueError):
            stair_riser(True, 20)

    # 試験名: 結果の単位（ミリメートル）と表示の形を確かめる
    def test_text_shows_millimeter_units(self):
        self.assertEqual(
            stair_riser_text(180.0, 300),
            "蹴上げ 180.0 ミリメートル、踏面 300 ミリメートル",
        )


if __name__ == "__main__":
    unittest.main()
