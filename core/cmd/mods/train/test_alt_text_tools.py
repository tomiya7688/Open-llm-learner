# 図の代替文（U2701）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"代替文の正常系・境界・不正入力が ValueError になることを確かめる"},
#  "処理":["定型の一文と、値なしの系列を確かめる","最大・最小の同値・整数化・複数系列を確かめる","未知の種類・空の系列・値が数でない場合などを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import alt_text_tools as at


# {"責務":{"_facts":"試験用の正しい事実を作る（個別の試験で書き換える）"},
#  "処理":["棒グラフ・売上・東西南北の 4 点の dict を返す"],
#  "引数":{},"戻り値":"dict",
#  "エラー":{},"補足":"呼び出すたびに新しい dict を返すので、試験同士で値が混ざらない。"}
def _facts():
    return {
        "kind": "棒グラフ",
        "title": "店舗の売上",
        "series": [{"name": "売上", "values": [80, 120, 30, 60]}],
        "labels": ["北", "東", "西", "南"],
    }


# {"責務":{"AltTextToolsTest":"chart_alt_text の代替文と不正入力の拒否を検査する unittest の試験群"}}
class AltTextToolsTest(unittest.TestCase):

    # {"責務":{"test_single_series_sentence":"系列が 1 つのときの定型の一文を確かめる"}}
    def test_single_series_sentence(self):
        text = at.chart_alt_text(_facts())
        self.assertEqual(
            text,
            "店舗の売上の棒グラフ。系列は売上。最大は東の120、最小は西の30。",
        )

    # {"責務":{"test_line_chart_kind":"折れ線の種類が文に入ることを確かめる"}}
    def test_line_chart_kind(self):
        facts = _facts()
        facts["kind"] = "折れ線"
        self.assertIn("折れ線。", at.chart_alt_text(facts))

    # {"責務":{"test_pie_chart_kind":"円グラフの種類が文に入ることを確かめる"}}
    def test_pie_chart_kind(self):
        facts = _facts()
        facts["kind"] = "円グラフ"
        self.assertIn("円グラフ。", at.chart_alt_text(facts))

    # {"責務":{"test_empty_series_says_no_value":"値が無い系列は「値なし」と書くことを確かめる"}}
    def test_empty_series_says_no_value(self):
        facts = {"kind": "棒グラフ", "title": "題", "series": [{"name": "A", "values": []}], "labels": []}
        self.assertEqual(at.chart_alt_text(facts), "題の棒グラフ。系列はA。値なし。")

    # {"責務":{"test_multiple_series_each_named":"系列が複数のとき、系列ごとに名前を付けて書くことを確かめる"}}
    def test_multiple_series_each_named(self):
        facts = {
            "kind": "折れ線",
            "title": "気温",
            "series": [
                {"name": "今年", "values": [3, 5]},
                {"name": "去年", "values": []},
            ],
            "labels": ["一月", "二月"],
        }
        self.assertEqual(
            at.chart_alt_text(facts),
            "気温の折れ線。系列は今年、去年。今年は最大は二月の5、最小は一月の3。去年は値なし。",
        )

    # {"責務":{"test_tie_uses_first_position":"最大・最小が同じ値のとき最初の位置のラベルを使うことを確かめる"}}
    def test_tie_uses_first_position(self):
        facts = _facts()
        facts["series"][0]["values"] = [5, 9, 5, 9]
        facts["labels"] = ["a", "b", "c", "d"]
        self.assertEqual(
            at.chart_alt_text(facts),
            "店舗の売上の棒グラフ。系列は売上。最大はbの9、最小はaの5。",
        )

    # {"責務":{"test_float_integer_shown_without_point":"整数に等しい小数は小数点を付けずに書くことを確かめる"}}
    def test_float_integer_shown_without_point(self):
        facts = _facts()
        facts["series"][0]["values"] = [2.0, 0.5]
        facts["labels"] = ["x", "y"]
        self.assertEqual(
            at.chart_alt_text(facts),
            "店舗の売上の棒グラフ。系列は売上。最大はxの2、最小はyの0.5。",
        )

    # {"責務":{"test_single_value_is_both_max_and_min":"値が 1 つだけなら最大と最小が同じになることを確かめる"}}
    def test_single_value_is_both_max_and_min(self):
        facts = {"kind": "円グラフ", "title": "内訳", "series": [{"name": "計", "values": [7]}], "labels": ["全体"]}
        self.assertEqual(at.chart_alt_text(facts), "内訳の円グラフ。系列は計。最大は全体の7、最小は全体の7。")

    # {"責務":{"test_negative_and_zero_values_allowed":"負の値と 0 は数として受け付けることを確かめる"}}
    def test_negative_and_zero_values_allowed(self):
        facts = _facts()
        facts["series"][0]["values"] = [-4, 0, 3, -1]
        self.assertEqual(
            at.chart_alt_text(facts),
            "店舗の売上の棒グラフ。系列は売上。最大は西の3、最小は北の-4。",
        )

    # {"責務":{"test_unknown_kind_rejected":"未知の図の種類が ValueError になることを確かめる"}}
    def test_unknown_kind_rejected(self):
        facts = _facts()
        facts["kind"] = "散布図"
        with self.assertRaises(ValueError):
            at.chart_alt_text(facts)

    # {"責務":{"test_empty_series_list_rejected":"系列が空の list のとき ValueError になることを確かめる"}}
    def test_empty_series_list_rejected(self):
        facts = _facts()
        facts["series"] = []
        with self.assertRaises(ValueError):
            at.chart_alt_text(facts)

    # {"責務":{"test_non_number_value_rejected":"値が数でない（文字・bool）とき ValueError になることを確かめる"}}
    def test_non_number_value_rejected(self):
        for bad in ("12", True, None):
            facts = _facts()
            facts["series"][0]["values"] = [1, bad, 3, 4]
            with self.assertRaises(ValueError):
                at.chart_alt_text(facts)

    # {"責務":{"test_non_finite_value_rejected":"NaN と無限大の値が ValueError になることを確かめる"}}
    def test_non_finite_value_rejected(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            facts = _facts()
            facts["series"][0]["values"] = [1, bad, 3, 4]
            with self.assertRaises(ValueError):
                at.chart_alt_text(facts)

    # {"責務":{"test_label_count_mismatch_rejected":"ラベルの数が値の数と違うとき ValueError になることを確かめる"}}
    def test_label_count_mismatch_rejected(self):
        facts = _facts()
        facts["labels"] = ["北", "東"]
        with self.assertRaises(ValueError):
            at.chart_alt_text(facts)

    # {"責務":{"test_empty_title_rejected":"題が空の文字のとき ValueError になることを確かめる"}}
    def test_empty_title_rejected(self):
        facts = _facts()
        facts["title"] = "   "
        with self.assertRaises(ValueError):
            at.chart_alt_text(facts)

    # {"責務":{"test_facts_must_be_dict":"facts が dict でないとき ValueError になることを確かめる"}}
    def test_facts_must_be_dict(self):
        for bad in (None, [], "棒グラフ"):
            with self.assertRaises(ValueError):
                at.chart_alt_text(bad)

    # {"責務":{"test_series_name_empty_rejected":"系列の名前が空のとき ValueError になることを確かめる"}}
    def test_series_name_empty_rejected(self):
        facts = _facts()
        facts["series"][0]["name"] = ""
        with self.assertRaises(ValueError):
            at.chart_alt_text(facts)


if __name__ == "__main__":
    unittest.main()
