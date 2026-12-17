import unittest

from neo_blank_line_check import blank_line_check


class BlankLineCheckTest(unittest.TestCase):
    # 正常系: 件数と割合の表示を確認する

    def test_counts_blank_lines_and_ratio(self):
        result = blank_line_check(["a", "", "  ", "b"])
        self.assertEqual(result, {"ok": False, "blank": 2, "ratio_text": "50%"})

    def test_all_lines_filled_is_ok(self):
        result = blank_line_check(["a", "b", "c"])
        self.assertEqual(result, {"ok": True, "blank": 0, "ratio_text": "0%"})

    # 境界値: 空リストと四捨五入を確認する

    def test_empty_list_is_ok_with_zero_percent(self):
        result = blank_line_check([])
        self.assertEqual(result, {"ok": True, "blank": 0, "ratio_text": "0%"})

    def test_quarter_is_25_percent(self):
        result = blank_line_check(["a", "", "b", "c"])
        self.assertEqual(result["ratio_text"], "25%")

    def test_half_rounds_up(self):
        # 1 / 8 = 12.5% は切り上げて 13%
        result = blank_line_check(["", "a", "b", "c", "d", "e", "f", "g"])
        self.assertEqual(result["ratio_text"], "13%")

    def test_tab_and_fullwidth_space_count_as_blank(self):
        result = blank_line_check(["\t", "\u3000"])
        self.assertEqual(result, {"ok": False, "blank": 2, "ratio_text": "100%"})

    # 拒否系: 型違いを確認する

    def test_rejects_non_str_element(self):
        with self.assertRaises(TypeError):
            blank_line_check(["a", 1])

    def test_rejects_none_element(self):
        with self.assertRaises(TypeError):
            blank_line_check(["a", None])

    def test_rejects_non_list_input(self):
        with self.assertRaises(TypeError):
            blank_line_check(("a", "b"))
        with self.assertRaises(TypeError):
            blank_line_check(None)


if __name__ == "__main__":
    unittest.main()
