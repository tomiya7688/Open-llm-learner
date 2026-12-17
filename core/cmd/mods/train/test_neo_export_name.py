# neo_export_name の試験。正常な名前の連結、安全でない文字の置き換え、空・型違いの拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_export_name import export_filename


# {"責務":{"ExportFilenameTest":"export_filename の連結、安全でない文字の「_」への置き換え、空と型違いの拒否を確かめる"},
#  "処理":["安全な文字だけの入力が「名前-バージョン」になるか確かめる","空白・記号・日本語が「_」になるか確かめる","「.」と「_」は残ることを確かめる","空文字と型違いを拒否するか確かめる"]}
class ExportFilenameTest(unittest.TestCase):
    # 正常: 安全な文字だけなら、そのまま「-」で連結する
    def test_safe_characters_kept(self):
        self.assertEqual(export_filename("llama-3", "v1.2"), "llama-3-v1.2")

    # 正常: 「_」と「.」は残す
    def test_underscore_and_dot_kept(self):
        self.assertEqual(export_filename("my_model", "1.0.0"), "my_model-1.0.0")

    # 正常: 空白・「/」・日本語は 1 文字ずつ「_」に置き換える
    def test_unsafe_characters_replaced(self):
        self.assertEqual(export_filename("a b/c", "x:y"), "a_b_c-x_y")
        self.assertEqual(export_filename("モデルA", "v1"), "___A-v1")

    # 拒否: 空文字の model か version は ValueError
    def test_empty_input_rejected(self):
        with self.assertRaises(ValueError):
            export_filename("", "v1")
        with self.assertRaises(ValueError):
            export_filename("model", "")

    # 拒否: str でない入力は TypeError
    def test_non_str_rejected(self):
        with self.assertRaises(TypeError):
            export_filename(None, "v1")
        with self.assertRaises(TypeError):
            export_filename("model", 1)


if __name__ == "__main__":
    unittest.main()
