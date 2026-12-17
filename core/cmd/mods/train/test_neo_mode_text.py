# neo_mode_text の試験。3 種のモードの名前と、拒否される入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_mode_text import mode_label


# {"責務":{"ModeLabelTest":"mode_label の日本語の名前、未知のモード、型の違う入力を確かめる"},
#  "処理":["3 種のモードの名前を確かめる","未知のモード（大文字・空文字を含む）が ValueError になることを確かめる","型の違う入力が TypeError になることを確かめる"]}
class ModeLabelTest(unittest.TestCase):
    # 正常: idle は待機中
    def test_idle_label(self):
        self.assertEqual(mode_label("idle"), "待機中")

    # 正常: responding は応答中、full は全力
    def test_responding_and_full_labels(self):
        self.assertEqual(mode_label("responding"), "応答中")
        self.assertEqual(mode_label("full"), "全力")

    # 拒否: 未知のモード、大文字、空文字は ValueError
    def test_unknown_mode_is_rejected(self):
        for mode in ("sleep", "IDLE", " full", ""):
            with self.subTest(mode=mode):
                with self.assertRaises(ValueError):
                    mode_label(mode)

    # 拒否: str 以外（None・数値・bool）は TypeError
    def test_non_str_is_rejected(self):
        for mode in (None, 0, False):
            with self.subTest(mode=mode):
                with self.assertRaises(TypeError):
                    mode_label(mode)


if __name__ == "__main__":
    unittest.main()
