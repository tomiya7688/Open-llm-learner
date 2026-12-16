# firewood_volume の試験（U4516）。cm を m に直して掛ける計算と、不正入力の ValueError を確かめる。
# {"責務":{"module":"薪の体積（firewood_volume）の試験を行う"},
#  "処理":["正常系の手計算の値を確かめる","不正入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import firewood_volume


# {"責務":{"FirewoodVolumeTest":"firewood_m3 の換算を unittest で確かめる"},
#  "処理":["cm を m に直して掛ける計算を手計算の値で確かめる","寸法と本数の不正入力を ValueError として確かめる"],
#  "フィールド":{},
#  "補足":["手計算: 100 cm × 50 cm × 40 cm × 1 本 = 0.2 m3"]}
class FirewoodVolumeTest(unittest.TestCase):
    # {"責務":{"test_cm_to_m_multiply":"cm を m に直して掛ける計算を確かめる"},
    #  "処理":["100 × 50 × 40 cm の 1 本が 0.2 m3 になることを確かめる","同じ薪を 3 本にすると 0.6 m3 になることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_cm_to_m_multiply(self):
        # 手計算: 100 × 50 × 40 = 200000 cm3 = 0.2 m3
        self.assertAlmostEqual(firewood_volume.firewood_m3(100, 50, 40, 1), 0.2)
        # 本数を掛けると 3 本で 0.6 m3
        self.assertAlmostEqual(firewood_volume.firewood_m3(100, 50, 40, 3), 0.6)

    # {"責務":{"test_invalid_inputs":"不正入力が ValueError になることを確かめる"},
    #  "処理":["寸法が 0 と負の値の時に拒否することを確かめる","本数が 0 と小数と bool の時に拒否することを確かめる","数でない値を拒否することを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_invalid_inputs(self):
        # 寸法が 0 以下は拒否する
        with self.assertRaises(ValueError):
            firewood_volume.firewood_m3(0, 50, 40, 1)
        with self.assertRaises(ValueError):
            firewood_volume.firewood_m3(100, -1, 40, 1)
        # 本数は 1 以上の整数のみ
        with self.assertRaises(ValueError):
            firewood_volume.firewood_m3(100, 50, 40, 0)
        with self.assertRaises(ValueError):
            firewood_volume.firewood_m3(100, 50, 40, 1.5)
        with self.assertRaises(ValueError):
            firewood_volume.firewood_m3(100, 50, 40, True)
        # 数でない値は拒否する
        with self.assertRaises(ValueError):
            firewood_volume.firewood_m3("100", 50, 40, 1)


if __name__ == "__main__":
    unittest.main()
