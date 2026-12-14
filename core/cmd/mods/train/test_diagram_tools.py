# diagram_tools の試験（U2204）。フローチャートと寸法の配置図の要素数、XML エスケープ、入力の拒否を確かめる。
# {"責務":{"test_diagram_tools":"図の SVG の描画と入力の拒否を確かめる"},
#  "処理":["フローチャートの節と矢印の要素数を数える","寸法の配置図の矩形数と縮尺を確かめる","タイトルと文字の XML エスケープを確かめる","不正な入力（空・id 重複・存在しない矢印の端・非有限の寸法）を拒否することを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":{"ファイル":"なし"}}
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diagram_tools  # noqa: E402


class FlowchartSvgTest(unittest.TestCase):
    # {"責務":{"FlowchartSvgTest":"フローチャート SVG の描画と入力の拒否"},"処理":["要素数を数える","矢印の向きと迂回路を確かめる","不正な入力を拒否する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_node_and_arrow_counts(self):
        # 基本の描画: 節の数だけ rect、矢印の数だけ path、ラベルは節の文字と矢印のラベル
        nodes = [("a", "開始"), ("b", "確認"), ("c", "終了")]
        arrows = [("a", "b"), ("b", "c", "はい")]
        svg = diagram_tools.flowchart_svg(nodes, arrows, "手順")
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.endswith("</svg>"))
        self.assertEqual(svg.count("<rect"), 3)
        self.assertEqual(svg.count('marker-end="url(#arrowhead)"'), 2)
        # 文字: タイトル 1 + 節 3 + 矢印のラベル 1
        self.assertEqual(svg.count("<text"), 5)
        self.assertIn("はい", svg)

    def test_adjacent_arrow_is_straight_and_skip_arrow_is_detour(self):
        # 隣の節への矢印は直線（L）、離れた節・戻る矢印・自分自身は迂回路（H と V）
        nodes = [("a", "A"), ("b", "B"), ("c", "C")]
        straight = diagram_tools.flowchart_svg(nodes, [("a", "b")], "")
        self.assertIn(" L", straight)
        self.assertNotIn(" H", straight)
        skip = diagram_tools.flowchart_svg(nodes, [("a", "c")], "")
        self.assertIn(" H", skip)
        back = diagram_tools.flowchart_svg(nodes, [("c", "a")], "")
        self.assertIn(" H", back)
        self_loop = diagram_tools.flowchart_svg(nodes, [("b", "b")], "")
        self.assertIn(" H", self_loop)

    def test_text_is_escaped(self):
        # タイトル・節・矢印のラベルの < と & はエスケープされ、生のまま残らない
        svg = diagram_tools.flowchart_svg([("a", "<開始>&")], [("a", "a", "<矢印>")], "A<B & C")
        self.assertIn("A&lt;B &amp; C", svg)
        self.assertIn("&lt;開始&gt;&amp;", svg)
        self.assertIn("&lt;矢印&gt;", svg)
        self.assertNotIn("<開始>", svg)
        self.assertNotIn("A<B", svg)

    def test_invalid_flowchart_rejected(self):
        # 空の節、id の重複、存在しない矢印の端、項目数の違い、文字列でないラベルは ValueError
        with self.assertRaises(ValueError):
            diagram_tools.flowchart_svg([], [], "")
        with self.assertRaises(ValueError):
            diagram_tools.flowchart_svg([("a", "A"), ("a", "B")], [], "")
        with self.assertRaises(ValueError):
            diagram_tools.flowchart_svg([("a", "A")], [("a", "z")], "")
        with self.assertRaises(ValueError):
            diagram_tools.flowchart_svg([("a", "A")], [("a",)], "")
        with self.assertRaises(ValueError):
            diagram_tools.flowchart_svg([("a", 1)], [], "")
        with self.assertRaises(ValueError):
            diagram_tools.flowchart_svg([("a", "")], [], "")


class RectLayoutSvgTest(unittest.TestCase):
    # {"責務":{"RectLayoutSvgTest":"寸法の配置図の描画と入力の拒否"},"処理":["矩形の数を数える","折り返しと縮尺を確かめる","不正な寸法を拒否する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_rect_count_and_dimension_text(self):
        # 基本の描画: 矩形の数は部材の件数と同じ。寸法は「幅×奥行き mm」で書く
        svg = diagram_tools.rect_layout_svg(
            [("居間", 4000, 3000), ("台所", 2500, 2000)], "間取り", max_width_mm=8000
        )
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.endswith("</svg>"))
        self.assertEqual(svg.count("<rect"), 2)
        self.assertIn("4000×3000 mm", svg)
        self.assertIn("2500×2000 mm", svg)

    def test_wrap_to_next_row_and_fit_width(self):
        # 行の最大幅を超える部材は次の行へ送られ、描画の幅は既定の 480 に合う
        # 最大幅 2200 mm: 1 行目に A と B（1000 + 間隔 100 + 1000 = 2100）、C は 2 行目の先頭へ
        pieces = [("A", 1000, 500), ("B", 1000, 500), ("C", 1000, 500)]
        placed, total_w, total_h = diagram_tools._pack_rows(pieces, 2200)
        self.assertEqual(placed[1][1], 1000 + diagram_tools.LAYOUT_GAP_MM)
        self.assertEqual(placed[2][1], 0)
        self.assertEqual(placed[2][2], 500 + diagram_tools.LAYOUT_GAP_MM)
        self.assertEqual(total_w, 2100)
        self.assertEqual(total_h, 600 + 500)
        svg = diagram_tools.rect_layout_svg(pieces, "")
        self.assertIn(f'width="{diagram_tools.LAYOUT_WIDTH}"', svg)

    def test_title_is_escaped(self):
        # タイトルと名前の XML エスケープ
        svg = diagram_tools.rect_layout_svg([("<寝室>&", 1000, 1000)], "平面 & <図>")
        self.assertIn("平面 &amp; &lt;図&gt;", svg)
        self.assertIn("&lt;寝室&gt;&amp;", svg)
        self.assertNotIn("<寝室>", svg)

    def test_invalid_sizes_rejected(self):
        # 空、負・0・NaN・無限大・bool の寸法、行の最大幅を超える部材、項目数の違い、名前の型違いは ValueError
        with self.assertRaises(ValueError):
            diagram_tools.rect_layout_svg([], "")
        with self.assertRaises(ValueError):
            diagram_tools.rect_layout_svg([("a", 0, 100)], "")
        with self.assertRaises(ValueError):
            diagram_tools.rect_layout_svg([("a", -1, 100)], "")
        with self.assertRaises(ValueError):
            diagram_tools.rect_layout_svg([("a", float("nan"), 100)], "")
        with self.assertRaises(ValueError):
            diagram_tools.rect_layout_svg([("a", math.inf, 100)], "")
        with self.assertRaises(ValueError):
            diagram_tools.rect_layout_svg([("a", True, 100)], "")
        with self.assertRaises(ValueError):
            diagram_tools.rect_layout_svg([("a", 3000, 100)], "", max_width_mm=2000)
        with self.assertRaises(ValueError):
            diagram_tools.rect_layout_svg([("a", 100)], "")
        with self.assertRaises(ValueError):
            diagram_tools.rect_layout_svg([(1, 100, 100)], "")


if __name__ == "__main__":
    unittest.main()
