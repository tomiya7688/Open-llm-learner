# chart_svg の試験（U1914）。棒の数、タイトルのエスケープ、入力の拒否（長さ違い・NaN・空）を確かめる。
# {"責務":{"test_chart_svg":"棒グラフ SVG の描画と入力の拒否を確かめる"},
#  "処理":["基本の描画で rect の数を数える","タイトルと文字の XML エスケープを確かめる","長さ違い・NaN・空の入力を拒否することを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":{"ファイル":"なし"}}
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart_svg  # noqa: E402


class BarChartSvgTest(unittest.TestCase):
    # {"責務":{"BarChartSvgTest":"棒グラフ SVG の描画と入力の拒否"},"処理":["描画の要素数を数える","エスケープを確かめる","不正な入力を拒否する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_rect_count_matches_values(self):
        # 基本の描画: 棒（rect）の数は値の件数と同じ
        svg = chart_svg.bar_chart_svg(["a", "b", "c"], [1, 2.5, -3], "表")
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.endswith("</svg>"))
        self.assertEqual(svg.count("<rect"), 3)
        # ラベルの文字も描かれる
        self.assertEqual(svg.count("<text"), 4)

    def test_title_is_escaped(self):
        # タイトルと文字の XML エスケープ: 生の < や & は残らず、&lt; や &amp; になる
        svg = chart_svg.bar_chart_svg(["<x>&"], [1], "A<B & C")
        self.assertIn("A&lt;B &amp; C", svg)
        self.assertNotIn("A<B", svg)
        self.assertIn("&lt;x&gt;&amp;", svg)
        self.assertNotIn("<x>", svg)

    def test_mismatched_lengths_rejected(self):
        # 長さ違いは ValueError
        with self.assertRaises(ValueError):
            chart_svg.bar_chart_svg(["a", "b"], [1], "表")
        with self.assertRaises(ValueError):
            chart_svg.bar_chart_svg(["a"], [1, 2], "表")

    def test_nan_rejected(self):
        # NaN と無限大は有限の数ではないので ValueError
        with self.assertRaises(ValueError):
            chart_svg.bar_chart_svg(["a", "b"], [1, float("nan")], "表")
        with self.assertRaises(ValueError):
            chart_svg.bar_chart_svg(["a"], [math.inf], "表")

    def test_empty_input_rejected(self):
        # 空の入力は ValueError
        with self.assertRaises(ValueError):
            chart_svg.bar_chart_svg([], [], "表")

    def test_non_string_label_and_bool_value_rejected(self):
        # ラベルは文字列だけ、値は bool を含めて数だけ
        with self.assertRaises(ValueError):
            chart_svg.bar_chart_svg([1], [1], "表")
        with self.assertRaises(ValueError):
            chart_svg.bar_chart_svg(["a"], [True], "表")


if __name__ == "__main__":
    unittest.main()
