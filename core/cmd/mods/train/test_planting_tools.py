# 植栽の株数の計算（U2322）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"格子の株数・端の株の扱い・負とゼロの拒否・株間が大きすぎる場合の拒否を確かめる"},
#  "処理":["plant_count_rect の格子の株数と条数を確かめる","plant_count_rect の端の株（両端を含む）を確かめる","plant_count_rect の切り捨てを確かめる","plant_count の正方形の株数を確かめる","負・ゼロの値の ValueError を確かめる","株間・条間が大きすぎる場合の ValueError を確かめる","不正な型（bool・nan・文字）の ValueError を確かめる","表示文の株数と苗の数を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import planting_tools as pt


# {"責務":{"PlantingToolsTest":"planting_tools の株数・苗の数・検査を確かめる unittest の試験群"}}
class PlantingToolsTest(unittest.TestCase):

    # {"責務":{"test_rect_grid_count":"長さ 10 m・幅 6 m・株間 2.5 m・条間 2 m の株数と条数が正しいことを確かめる"}}
    def test_rect_grid_count(self):
        r = pt.plant_count_rect(10, 6, 2.5, 2)
        # 1 条は 4 + 1 = 5 株、条数は 3 + 1 = 4 条で、株数は 20
        self.assertEqual(r["per_row"], 5)
        self.assertEqual(r["rows"], 4)
        self.assertEqual(r["count"], 20)

    # {"責務":{"test_rect_both_ends_counted":"両端の株が数に入り、株間と長さが同じ時は 2 株になることを確かめる"}}
    def test_rect_both_ends_counted(self):
        # 株間と長さが同じなら、両端に 1 株ずつ置くので 2 株
        r = pt.plant_count_rect(10, 10, 10, 10)
        self.assertEqual(r["per_row"], 2)
        self.assertEqual(r["rows"], 2)
        self.assertEqual(r["count"], 4)

    # {"責務":{"test_rect_truncates_partial_spacing":"割り切れない長さは切り捨てられることを確かめる"}}
    def test_rect_truncates_partial_spacing(self):
        # 10 ÷ 3 = 3.33… は 3 に切り捨て、+1 で 4 株
        r = pt.plant_count_rect(10, 10, 3, 3)
        self.assertEqual(r["per_row"], 4)
        self.assertEqual(r["count"], 16)

    # {"責務":{"test_rect_fractional_inputs":"小数の文字列と小数の入力を Decimal で正しく扱うことを確かめる"}}
    def test_rect_fractional_inputs(self):
        # 1.0 ÷ 0.25 = 4 は誤差なしで 4 + 1 = 5 株
        r = pt.plant_count_rect("1.0", 1.0, "0.25", 0.5)
        self.assertEqual(r["per_row"], 5)
        self.assertEqual(r["rows"], 3)
        self.assertEqual(r["count"], 15)

    # {"責務":{"test_square_matches_rect":"面積から求めた正方形の株数が、一辺を渡した長方形の株数と一致することを確かめる"}}
    def test_square_matches_rect(self):
        # 面積 16 m² は一辺 4 m の正方形
        square = pt.plant_count(16, 1, 1)
        rect = pt.plant_count_rect(4, 4, 1, 1)
        self.assertEqual(square["count"], rect["count"])
        self.assertEqual(square["count"], 25)
        self.assertEqual((square["rows"], square["per_row"]), (5, 5))

    # {"責務":{"test_square_truncation":"一辺が平方根で割り切れない時も切り捨てで数えることを確かめる"}}
    def test_square_truncation(self):
        # 面積 10 m² は一辺約 3.16 m で、株間 1 m なら 3 + 1 = 4 株
        r = pt.plant_count(10, 1, 1)
        self.assertEqual(r["per_row"], 4)
        self.assertEqual(r["count"], 16)

    # {"責務":{"test_seedlings_equal_count_and_display":"苗の数が株数と同じで、表示文に株数と余裕率なしの注記があることを確かめる"}}
    def test_seedlings_equal_count_and_display(self):
        r = pt.plant_count_rect(10, 6, 2.5, 2)
        self.assertIn("20 株", r["display"])
        self.assertIn("20 本", r["display"])
        self.assertIn("余裕率は含みません", r["display"])
        self.assertEqual(set(r.keys()), {"count", "rows", "per_row", "display"})

    # {"責務":{"test_zero_or_negative_rejected":"面積・長さ・間隔がゼロや負の時に ValueError になることを確かめる"}}
    def test_zero_or_negative_rejected(self):
        cases = [
            lambda: pt.plant_count(0, 1, 1),
            lambda: pt.plant_count(-4, 1, 1),
            lambda: pt.plant_count(4, 0, 1),
            lambda: pt.plant_count(4, 1, -0.5),
            lambda: pt.plant_count_rect(0, 4, 1, 1),
            lambda: pt.plant_count_rect(4, -1, 1, 1),
            lambda: pt.plant_count_rect(4, 4, 0, 1),
            lambda: pt.plant_count_rect(4, 4, 1, 0),
        ]
        for fn in cases:
            with self.subTest():
                with self.assertRaises(ValueError):
                    fn()

    # {"責務":{"test_spacing_larger_than_side_rejected":"株間や条間が辺より大きい時に ValueError になることを確かめる"}}
    def test_spacing_larger_than_side_rejected(self):
        # 株間 6 m は長さ 5 m より大きいので株が 0 になる
        with self.assertRaises(ValueError):
            pt.plant_count_rect(5, 10, 6, 2)
        # 条間 12 m は幅 10 m より大きいので株が 0 になる
        with self.assertRaises(ValueError):
            pt.plant_count_rect(10, 10, 2, 12)
        # 一辺 2 m の正方形に株間 5 m は置けない
        with self.assertRaises(ValueError):
            pt.plant_count(4, 5, 1)

    # {"責務":{"test_invalid_types_rejected":"bool・nan・inf・数でない文字の入力が ValueError になることを確かめる"}}
    def test_invalid_types_rejected(self):
        cases = [
            lambda: pt.plant_count_rect(True, 4, 1, 1),
            lambda: pt.plant_count_rect(float("nan"), 4, 1, 1),
            lambda: pt.plant_count_rect(float("inf"), 4, 1, 1),
            lambda: pt.plant_count(4, "abc", 1),
            lambda: pt.plant_count(None, 1, 1),
        ]
        for fn in cases:
            with self.subTest():
                with self.assertRaises(ValueError):
                    fn()


if __name__ == "__main__":
    unittest.main()
