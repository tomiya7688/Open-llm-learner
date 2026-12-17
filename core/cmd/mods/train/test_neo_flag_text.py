# neo_flag_text の試験。真偽の値の表記・bool 以外の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_flag_text import flag_text


# {"責務":{"FlagTextTest":"flag_text の「はい」「いいえ」、bool 以外の拒否を確かめる"},
#  "処理":["True と False の表記を確かめる","int の 1 や 0 を拒否するか確かめる","文字列と None を拒否するか確かめる"]}
class FlagTextTest(unittest.TestCase):
    # 正常: True は「はい」
    def test_true(self):
        self.assertEqual(flag_text(True), "はい")

    # 正常: False は「いいえ」
    def test_false(self):
        self.assertEqual(flag_text(False), "いいえ")

    # 拒否: int の 1 と 0 は TypeError
    def test_int_rejected(self):
        with self.assertRaises(TypeError):
            flag_text(1)
        with self.assertRaises(TypeError):
            flag_text(0)

    # 拒否: 文字列と None は TypeError
    def test_other_types_rejected(self):
        with self.assertRaises(TypeError):
            flag_text("yes")
        with self.assertRaises(TypeError):
            flag_text(None)


if __name__ == "__main__":
    unittest.main()
