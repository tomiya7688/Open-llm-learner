"""check_report.build_check_report の単体試験。"""

import unittest

from check_report import build_check_report


class BuildCheckReportTest(unittest.TestCase):
    # 正常: 文字化けが無ければ「問題は見つかりませんでした。」と返す。
    def test_no_bad_text_reports_no_problem(self):
        report = build_check_report([], {0: 2})
        self.assertIn("## 文字化け\n問題は見つかりませんでした。", report)

    # 正常: 文字化けの行番号と理由を箇条書きにする。
    def test_bad_text_lines_are_listed_with_line_and_reason(self):
        bad = [{"line": 3, "reason": "置換文字 U+FFFDを含む"}]
        report = build_check_report(bad, {})
        self.assertIn("## 文字化け\n- 行 3: 置換文字 U+FFFDを含む", report)
        self.assertNotIn("問題は見つかりませんでした。", report)

    # 正常: 入力の順を保って文字化けを並べる。
    def test_bad_text_keeps_input_order(self):
        bad = [
            {"line": 5, "reason": "制御文字 U+0007を含む"},
            {"line": 2, "reason": "置換文字 U+FFFDを含む"},
        ]
        report = build_check_report(bad, {})
        self.assertLess(report.index("行 5"), report.index("行 2"))

    # 正常: 長さの分布を区間の下限の昇順で件数つきに並べる。
    def test_length_hist_sorted_by_lower_bound(self):
        report = build_check_report([], {20: 4, 0: 7})
        self.assertIn("## 長さの分布\n- 下限 0 文字以上: 7 件\n- 下限 20 文字以上: 4 件", report)

    # 正常: 長さの分布が空なら「データがありません。」と返す。
    def test_empty_length_hist_reports_no_data(self):
        report = build_check_report([], {})
        self.assertTrue(report.endswith("## 長さの分布\nデータがありません。"))

    # 正常: 文字化けの節と長さの分布の節が、この順に見出し付きで並ぶ。
    def test_sections_appear_in_order_with_headings(self):
        report = build_check_report([], {0: 1})
        self.assertLess(report.index("## 文字化け"), report.index("## 長さの分布"))

    # 正常: 引数を書き換えない。
    def test_arguments_are_not_modified(self):
        bad = [{"line": 1, "reason": "制御文字 U+0001を含む"}]
        hist = {0: 1}
        build_check_report(bad, hist)
        self.assertEqual(bad, [{"line": 1, "reason": "制御文字 U+0001を含む"}])
        self.assertEqual(hist, {0: 1})

    # 異常: bad_text が list でなければ TypeError。
    def test_bad_text_not_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            build_check_report(("x",), {})

    # 異常: bad_text の要素が dict でなければ TypeError。
    def test_bad_text_item_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            build_check_report(["1行目"], {})

    # 異常: bad_text の line が int でなければ TypeError（bool も不正）。
    def test_bad_text_line_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            build_check_report([{"line": "3", "reason": "x"}], {})
        with self.assertRaises(TypeError):
            build_check_report([{"line": True, "reason": "x"}], {})

    # 異常: bad_text の reason が str でなければ TypeError。
    def test_bad_text_reason_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            build_check_report([{"line": 1, "reason": None}], {})

    # 異常: length_hist が dict でなければ TypeError。
    def test_length_hist_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            build_check_report([], [(0, 1)])

    # 異常: length_hist のキーが int でなければ TypeError。
    def test_length_hist_key_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            build_check_report([], {"0": 1})

    # 異常: length_hist の値（件数）が int でなければ TypeError。
    def test_length_hist_value_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            build_check_report([], {0: 1.5})


if __name__ == "__main__":
    unittest.main()
