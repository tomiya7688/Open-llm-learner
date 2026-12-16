# bulb_planting_depth（U5018）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"球根の植える深さの計算と、拒否する入力を試験する"}}
import unittest

from bulb_planting_depth import bulb_planting_depth


class BulbPlantingDepthTest(unittest.TestCase):
    # {"責務":{"BulbPlantingDepthTest":"bulb_planting_depth の深さと、拒否する入力を試験する"}}

    # 試験名: 植える深さは球根の高さの二倍に、土の種類ごとの余裕を足して求める
    def test_depth_is_twice_height_plus_soil_margin(self):
        # 高さ 4 cm の球根を壌土に植えると、8 + 2 = 10.0 cm
        self.assertEqual(bulb_planting_depth(4, "壌土")["depth_cm"], 10.0)
        # 同じ球根でも砂質土は余裕が 1 cm なので 9.0 cm
        self.assertEqual(bulb_planting_depth(4, "砂質土")["depth_cm"], 9.0)
        # 粘土は余裕が 3 cm なので 11.0 cm
        self.assertEqual(bulb_planting_depth(4, "粘土")["depth_cm"], 11.0)

    # 試験名: 小数の高さは小数第一位に丸めて返す
    def test_fractional_height_is_rounded_to_one_decimal(self):
        # 高さ 2.25 cm は 4.5 + 2.0 = 6.5 cm
        self.assertEqual(bulb_planting_depth(2.25, "壌土")["depth_cm"], 6.5)

    # 試験名: 結果の単位（センチメートル）と表示の文の形を確かめる
    def test_unit_and_text_form(self):
        result = bulb_planting_depth(4, "壌土")
        self.assertEqual(result["unit"], "センチメートル")
        self.assertEqual(result["text"], "植える深さは 10.0 センチメートル")

    # 試験名: 負の値や範囲外の球根の高さ、数値でない値は拒否する
    def test_rejects_out_of_range_height(self):
        # 負の高さ
        with self.assertRaises(ValueError):
            bulb_planting_depth(-4, "壌土")
        # 0 は球根として扱わない
        with self.assertRaises(ValueError):
            bulb_planting_depth(0, "壌土")
        # 30 cm を超える
        with self.assertRaises(ValueError):
            bulb_planting_depth(31, "壌土")
        # 文字列は高さとして扱わない
        with self.assertRaises(ValueError):
            bulb_planting_depth("4", "壌土")

    # 試験名: 表にない土の種類は拒否する
    def test_rejects_unknown_soil(self):
        with self.assertRaises(ValueError):
            bulb_planting_depth(4, "礫")


if __name__ == "__main__":
    unittest.main()
