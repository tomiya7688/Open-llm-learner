"""bad_text_repair.repair_bad_text の単体試験。"""

import unittest

from bad_text_repair import repair_bad_text


class RepairBadTextTest(unittest.TestCase):
    # remove: 制御文字（U+0000〜U+001F、U+007F）と U+FFFD を取り除く。
    def test_remove_drops_control_chars_and_replacement_char(self):
        result = repair_bad_text(["a\x00b\x1fc\x7fd\ufffde"], "remove")
        self.assertEqual(result, ["abcde"])

    # remove: タブ・改行・復帰は文章の構造に必要なので残す。
    def test_remove_keeps_tab_newline_and_carriage_return(self):
        result = repair_bad_text(["a\tb\nc\rd"], "remove")
        self.assertEqual(result, ["a\tb\nc\rd"])

    # replace: U+FFFD を ? に置き換え、制御文字は取り除く。
    def test_replace_turns_replacement_char_into_question_mark(self):
        result = repair_bad_text(["x\ufffdy\x01z"], "replace")
        self.assertEqual(result, ["x?yz"])

    # replace: タブは残す（制御文字の除去でも構造文字は消さない）。
    def test_replace_keeps_tab(self):
        result = repair_bad_text(["\ufffd\tq"], "replace")
        self.assertEqual(result, ["?\tq"])

    # 行数: 空の行も含め、入力と同じ行数を返す。
    def test_keeps_line_count_including_empty_lines(self):
        lines = ["", "\ufffd", "abc", "\x00"]
        result = repair_bad_text(lines, "remove")
        self.assertEqual(result, ["", "", "abc", ""])
        self.assertEqual(len(result), len(lines))

    # 空のリスト: 空のリストを返す。
    def test_empty_list_returns_empty_list(self):
        self.assertEqual(repair_bad_text([], "remove"), [])
        self.assertEqual(repair_bad_text([], "replace"), [])

    # 副作用なし: 入力のリストと文字列は変更しない。
    def test_does_not_modify_input(self):
        lines = ["a\ufffd\x00"]
        repair_bad_text(lines, "replace")
        self.assertEqual(lines, ["a\ufffd\x00"])

    # 不正な mode: remove と replace 以外は ValueError。
    def test_invalid_mode_raises_value_error(self):
        for mode in ("", "REMOVE", "drop", "replace ", None, 1):
            with self.subTest(mode=mode):
                with self.assertRaises(ValueError):
                    repair_bad_text(["a"], mode)

    # 型: lines が list でなければ TypeError（tuple や str も含む）。
    def test_non_list_lines_raises_type_error(self):
        for lines in (("a",), "abc", None):
            with self.subTest(lines=lines):
                with self.assertRaises(TypeError):
                    repair_bad_text(lines, "remove")

    # 型: 要素が str でなければ TypeError。
    def test_non_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            repair_bad_text(["ok", 3], "remove")


if __name__ == "__main__":
    unittest.main()
