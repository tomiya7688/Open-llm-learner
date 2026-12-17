# photo_scale_percent（U5516）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"縮小の率の計算、四捨五入、範囲外の入力の拒否、結果の型と表示を試験する"}}
import unittest

from photo_scale_percent import photo_scale_percent


class PhotoScalePercentTest(unittest.TestCase):
    # {"責務":{"PhotoScalePercentTest":"photo_scale_percent の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値の縮小の率を小数第一位で確かめる
    def test_representative_values(self):
        # 半分の幅は 50.0 パーセント
        self.assertEqual(photo_scale_percent(4000, 2000), 50.0)
        # 3 分の 1 は 33.3 パーセントに四捨五入される
        self.assertEqual(photo_scale_percent(3000, 1000), 33.3)
        # 2 分の 3（66.666…）は小数第二位以下を見て 66.7 に四捨五入される
        self.assertEqual(photo_scale_percent(3000, 2000), 66.7)
        # 目標と元が同じなら 100.0 パーセント
        self.assertEqual(photo_scale_percent(1280, 1280), 100.0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        # 負の幅は拒否する
        with self.assertRaises(ValueError):
            photo_scale_percent(-100, 50)
        # 元の幅が 0 や上限の 20000 を超える時は拒否する
        with self.assertRaises(ValueError):
            photo_scale_percent(0, 0)
        with self.assertRaises(ValueError):
            photo_scale_percent(20001, 100)
        # 目標が元より大きい時は拒否する
        with self.assertRaises(ValueError):
            photo_scale_percent(1000, 1001)
        # 目標が 0 の時は拒否する（判断: 下限は 1）
        with self.assertRaises(ValueError):
            photo_scale_percent(1000, 0)
        # 整数でない値と bool は拒否する
        with self.assertRaises(ValueError):
            photo_scale_percent(1000.5, 500)
        with self.assertRaises(ValueError):
            photo_scale_percent(True, 1)

    # 試験名: 結果は小数第一位までの float で、単位はパーセント
    def test_result_is_float_with_one_decimal(self):
        result = photo_scale_percent(3000, 1000)
        # 結果の型は float
        self.assertIsInstance(result, float)
        # 表示の形は小数第一位までで、パーセントとして書ける
        self.assertEqual(f"{result:.1f}%", "33.3%")
        self.assertEqual(f"{photo_scale_percent(4000, 2000):.1f}%", "50.0%")


if __name__ == "__main__":
    unittest.main()
