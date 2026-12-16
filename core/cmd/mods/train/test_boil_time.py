# boil_time（U4606）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"茹で時間の計算と、表に無い入力の拒否を試験する"}}
import unittest

from boil_time import boil_minutes


# 試験用の表（実際の茹で時間の値ではなく、試験のための仮の値）
SIZE_BASE = {"小": 6, "中": 7, "大": 8}
FIRMNESS_ADD = {"半熟": 0, "固ゆで": 4}


class BoilMinutesTest(unittest.TestCase):
    # {"責務":{"BoilMinutesTest":"boil_minutes の計算結果と拒否する入力を試験する"}}

    # 試験名: 大きさの基準時間に固さの加算を足す
    def test_adds_firmness_to_size_base(self):
        # 中の基準に固ゆでの加算を足す
        self.assertEqual(boil_minutes("中", "固ゆで", SIZE_BASE, FIRMNESS_ADD), 11)
        self.assertEqual(boil_minutes("大", "半熟", SIZE_BASE, FIRMNESS_ADD), 8)

    # 表に無い大きさや固さは推測せず拒否する
    def test_rejects_unknown_size_or_firmness(self):
        with self.assertRaises(ValueError):
            boil_minutes("特大", "半熟", SIZE_BASE, FIRMNESS_ADD)
        with self.assertRaises(ValueError):
            boil_minutes("中", "生", SIZE_BASE, FIRMNESS_ADD)

    # 表が辞書でない、値が数でない時は拒否する
    def test_rejects_invalid_table(self):
        with self.assertRaises(ValueError):
            boil_minutes("中", "半熟", ["中"], FIRMNESS_ADD)
        with self.assertRaises(ValueError):
            boil_minutes("中", "半熟", {"中": "七"}, FIRMNESS_ADD)


if __name__ == "__main__":
    unittest.main()
