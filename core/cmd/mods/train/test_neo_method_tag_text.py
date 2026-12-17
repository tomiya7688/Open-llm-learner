# neo_method_tag_text の試験。4 種の符号の表示と未知の符号・型違いの拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_method_tag_text import method_tag


# {"責務":{"MethodTagTest":"method_tag の符号ごとの表示と未知の符号・型違いの拒否を確かめる"}}
class MethodTagTest(unittest.TestCase):
    # 正常: tah と gru は対応する表示文字列になる
    def test_tah_and_gru(self):
        self.assertEqual(method_tag("tah"), "[TAH] 適応型ハイブリッド")
        self.assertEqual(method_tag("gru"), "[GRU] 門付き再帰")

    # 正常: ssm と transformer も対応する表示文字列になる
    def test_ssm_and_transformer(self):
        self.assertEqual(method_tag("ssm"), "[SSM] 状態空間")
        self.assertEqual(method_tag("transformer"), "[TF] 注意機構")

    # 拒否: 未知の符号と大文字の符号は ValueError
    def test_unknown_code_rejected(self):
        with self.assertRaises(ValueError):
            method_tag("lstm")
        with self.assertRaises(ValueError):
            method_tag("TAH")

    # 拒否: str 以外は TypeError
    def test_non_str_rejected(self):
        with self.assertRaises(TypeError):
            method_tag(None)
        with self.assertRaises(TypeError):
            method_tag(1)


if __name__ == "__main__":
    unittest.main()
