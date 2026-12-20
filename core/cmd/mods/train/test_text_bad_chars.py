# 判断: find_bad_text の規則（制御文字・置換文字の検出、除外文字、型の誤り）を、代表的な入力で確かめる。
import unittest

from text_bad_chars import find_bad_text


# {
#   "責務": { "TestFindBadText": "find_bad_text の検出結果と例外を検査する" },
#   "処理": ["正常な入力、制御文字、置換文字、除外文字、型の誤りをそれぞれ確かめる"],
#   "引数": {},
#   "戻り値": {},
#   "フィールド": {},
#   "副作用": "なし",
#   "エラー": {},
#   "補足": ["行番号は1始まり"]
# }
class TestFindBadText(unittest.TestCase):
    # 問題のない行は報告しないことを確かめる
    def test_clean_lines_return_empty_list(self):
        self.assertEqual(find_bad_text(["こんにちは", "abc 123"]), [])

    # 空の一覧は空の結果になることを確かめる
    def test_empty_list_returns_empty_list(self):
        self.assertEqual(find_bad_text([]), [])

    # タブ・改行・復帰は制御文字として扱わないことを確かめる
    def test_tab_newline_carriage_return_are_allowed(self):
        self.assertEqual(find_bad_text(["a\tb", "c\nd", "e\rf"]), [])

    # U+0000 の制御文字を検出し、行番号と理由を返すことを確かめる
    def test_nul_character_is_detected(self):
        result = find_bad_text(["ok", "a\x00b"])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["line"], 2)
        self.assertIn("U+0000", result[0]["reason"])

    # U+001F の境界の制御文字を検出することを確かめる
    def test_unit_separator_boundary_is_detected(self):
        result = find_bad_text(["\x1f"])
        self.assertEqual(result[0]["line"], 1)
        self.assertIn("U+001F", result[0]["reason"])

    # U+007F（DEL）を検出することを確かめる
    def test_delete_character_is_detected(self):
        result = find_bad_text(["x\x7fy"])
        self.assertEqual(result[0]["line"], 1)
        self.assertIn("U+007F", result[0]["reason"])

    # U+0020（空白）と U+0080 は制御文字として扱わないことを確かめる
    def test_space_and_c1_boundary_are_not_controls(self):
        self.assertEqual(find_bad_text([" ", "\x80"]), [])

    # 置換文字 U+FFFD を検出することを確かめる
    def test_replacement_character_is_detected(self):
        result = find_bad_text(["正常", "文字\ufffd化け"])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["line"], 2)
        self.assertIn("U+FFFD", result[0]["reason"])

    # 同じ行に複数の種類があっても1件にまとめることを確かめる
    def test_multiple_kinds_in_one_line_are_one_entry(self):
        result = find_bad_text(["\x07\ufffd\x07"])
        self.assertEqual(len(result), 1)
        self.assertIn("U+0007", result[0]["reason"])
        self.assertIn("U+FFFD", result[0]["reason"])

    # 報告の順序が行番号の昇順になることを確かめる
    def test_results_keep_line_order(self):
        result = find_bad_text(["\x01", "ok", "\ufffd", "\x02"])
        self.assertEqual([item["line"] for item in result], [1, 3, 4])

    # 理由が日本語で「を含む」で終わることを確かめる
    def test_reason_is_japanese_sentence(self):
        result = find_bad_text(["\x01"])
        self.assertTrue(result[0]["reason"].endswith("を含む"))

    # 文字列でない引数は TypeError になることを確かめる
    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            find_bad_text("abc")
        with self.assertRaises(TypeError):
            find_bad_text(None)

    # 要素が文字列でない場合は TypeError になることを確かめる
    def test_non_string_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            find_bad_text(["ok", 3])

    # 引数の一覧を書き換えないことを確かめる
    def test_input_list_is_not_modified(self):
        lines = ["a\x01", "b"]
        find_bad_text(lines)
        self.assertEqual(lines, ["a\x01", "b"])


if __name__ == "__main__":
    unittest.main()
