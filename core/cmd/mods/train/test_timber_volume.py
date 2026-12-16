# timber_volume（U4723）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"木材の体積の計算と拒否する入力を試験する"}}
import unittest

from timber_volume import timber_volume_m3


class TimberVolumeTest(unittest.TestCase):
    # {"責務":{"TimberVolumeTest":"timber_volume_m3 の計算結果と拒否する入力を試験する"}}

    # 試験名: 縦と横と長さを掛け、立方メートルに直して小数第三位に丸める
    def test_multiplies_dimensions_and_rounds_to_three_decimals(self):
        # 〇・一 m × 〇・一 m × 〇・一 m は 0.001 m³、一・五 × 二 × 三 は 9.0 m³
        self.assertEqual(timber_volume_m3(0.1, 0.1, 0.1), 0.001)
        self.assertEqual(timber_volume_m3(1.5, 2, 3), 9.0)
        # 一 × 一 × 〇・〇〇〇五 m³ は小数第三位で四捨五入して 0.001 m³
        self.assertEqual(timber_volume_m3(1, 1, 0.0005), 0.001)
        # 〇・〇〇〇四五 m³ 相当は 0.0 m³ に丸まる
        self.assertEqual(timber_volume_m3(0.1, 0.1, 0.0045), 0.0)

    # 寸法が 0 以下の時は拒否する
    def test_rejects_non_positive_dimensions(self):
        with self.assertRaises(ValueError):
            timber_volume_m3(0, 1, 1)
        with self.assertRaises(ValueError):
            timber_volume_m3(1, -1, 1)
        with self.assertRaises(ValueError):
            timber_volume_m3(1, 1, -2)

    # 数値でない寸法は拒否する
    def test_rejects_non_numeric_dimensions(self):
        with self.assertRaises(ValueError):
            timber_volume_m3("1", 1, 1)
        with self.assertRaises(ValueError):
            timber_volume_m3(1, 1, True)
