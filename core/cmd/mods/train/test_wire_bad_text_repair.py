"""wire_bad_text_repair の配信 op の試験です。"""

import unittest

from wire_bad_text_repair import OP_NAME, run


class WireBadTextRepairTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_bad_text_repair_op")

    def test_remove_mode_result(self):
        # remove で制御文字と U+FFFD が取り除かれるか確かめる
        result = run({"lines": ["a\x01b\ufffdc", "\x7fok"], "mode": "remove"})
        self.assertEqual(result, {"repaired": ["abc", "ok"]})

    def test_replace_mode_result(self):
        # replace で U+FFFD が ? に置き換わり、制御文字は取り除かれるか確かめる
        result = run({"lines": ["a\x02\ufffdb"], "mode": "replace"})
        self.assertEqual(result, {"repaired": ["a?b"]})

    def test_tab_and_newline_kept(self):
        # タブ・改行・復帰は文章の構造として残るか確かめる
        result = run({"lines": ["x\ty\r\nz"], "mode": "remove"})
        self.assertEqual(result, {"repaired": ["x\ty\r\nz"]})

    def test_line_count_unchanged(self):
        # 行数は入力と同じで、入力のリストは変更されないか確かめる
        lines = ["\ufffd", "", "abc"]
        result = run({"lines": lines, "mode": "remove"})
        self.assertEqual(len(result["repaired"]), 3)
        self.assertEqual(lines, ["\ufffd", "", "abc"])

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("lines", ["a"]), ("mode", "remove")])

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({"mode": "remove"})
        with self.assertRaises(ValueError):
            run({"lines": ["a"]})

    def test_invalid_mode_raises_value_error(self):
        # 許されない mode は repair_bad_text の ValueError をそのまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"lines": ["a"], "mode": "drop"})

    def test_lines_not_list_raises_type_error(self):
        # lines が list でなければ repair_bad_text の TypeError を伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"lines": ("a",), "mode": "remove"})


if __name__ == "__main__":
    unittest.main()
