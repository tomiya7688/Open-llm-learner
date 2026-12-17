# neo_cmd_text の試験。成功・失敗の行と、型違い・欠け・改行の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_cmd_text import command_line


# {"責務":{"CommandLineTest":"command_line の成功・失敗の行と、不正な結果の拒否を確かめる"},
#  "処理":["ok に応じて「成功: 」「失敗: 」の行になることを確かめる","ok が bool でない時、message が無い時、型違いや改行の時に例外になることを確かめる"]}
class CommandLineTest(unittest.TestCase):
    # 正常: ok が True なら「成功: 」が付く
    def test_success_line(self):
        self.assertEqual(command_line({"ok": True, "message": "保存しました"}), "成功: 保存しました")

    # 正常: ok が False なら「失敗: 」が付く
    def test_failure_line(self):
        self.assertEqual(command_line({"ok": False, "message": "ファイルがありません"}), "失敗: ファイルがありません")

    # 正常: 空文字の message でも見出しだけの一行を返す
    def test_empty_message_keeps_prefix(self):
        self.assertEqual(command_line({"ok": True, "message": ""}), "成功: ")

    # 拒否: ok が bool でない（整数の 1）と ValueError になる
    def test_non_bool_ok_is_rejected(self):
        with self.assertRaises(ValueError):
            command_line({"ok": 1, "message": "x"})

    # 拒否: ok が無い・message が無いと ValueError になる
    def test_missing_keys_are_rejected(self):
        with self.assertRaises(ValueError):
            command_line({"message": "x"})
        with self.assertRaises(ValueError):
            command_line({"ok": True})

    # 拒否: 結果が辞書でない時と、message が str でない時は TypeError になる
    def test_wrong_types_are_rejected(self):
        with self.assertRaises(TypeError):
            command_line(["ok", True])
        with self.assertRaises(TypeError):
            command_line({"ok": True, "message": 3})

    # 拒否: message に改行があると ValueError になる（一行を保つため）
    def test_multiline_message_is_rejected(self):
        with self.assertRaises(ValueError):
            command_line({"ok": True, "message": "1行目\n2行目"})


if __name__ == "__main__":
    unittest.main()
