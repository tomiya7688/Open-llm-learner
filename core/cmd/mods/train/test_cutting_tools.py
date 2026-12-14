# 板材の取り数の計算（U2313）の試験。標準ライブラリの unittest だけを使う。
import unittest
from decimal import Decimal

from cutting_tools import cut_plan, cut_yield


class CutYieldTest(unittest.TestCase):
    # 縦の並べ方が多い時は縦を選び、残りを確かめる
    def test_chooses_tate_when_it_gives_more(self):
        r = cut_yield(2400, 1000, 600, 300, 0)
        self.assertEqual(r["count"], 12)
        self.assertEqual(r["layout"], "縦")
        self.assertEqual(r["remain_length"], Decimal("0"))
        self.assertEqual(r["remain_width"], Decimal("100"))

    # 部材を回した方が多い時は横を選ぶ
    def test_chooses_yoko_when_rotated_gives_more(self):
        r = cut_yield(2400, 1000, 300, 600, 0)
        self.assertEqual(r["count"], 12)
        self.assertEqual(r["layout"], "横")

    # 同じ個数の時は縦を選ぶ
    def test_tie_prefers_tate(self):
        r = cut_yield(1200, 1200, 600, 300, 0)
        # 縦は 2×4、横は 4×2 で、どちらも 8 個
        self.assertEqual(r["count"], 8)
        self.assertEqual(r["layout"], "縦")

    # 刃の幅があると、同じ板から取れる個数が減る
    def test_kerf_reduces_count(self):
        without = cut_yield(1000, 250, 250, 250, 0)
        with_kerf = cut_yield(1000, 250, 250, 250, 10)
        self.assertEqual(without["count"], 4)
        self.assertEqual(with_kerf["count"], 3)
        # 刃の幅を含めた残りは 1000 - (3×250 + 2×10) = 230
        self.assertEqual(with_kerf["remain_length"], Decimal("230"))

    # 部材が板より大きい時は個数 0 で、残りは板の寸法のまま
    def test_part_larger_than_board_gives_zero(self):
        r = cut_yield(500, 300, 600, 100, 0)
        self.assertEqual(r["count"], 0)
        self.assertEqual(r["remain_length"], Decimal("500"))
        self.assertEqual(r["remain_width"], Decimal("300"))

    # 寸法が 0 以下や負の時は ValueError
    def test_non_positive_dimension_raises(self):
        with self.assertRaises(ValueError):
            cut_yield(-1, 1000, 600, 300, 0)
        with self.assertRaises(ValueError):
            cut_yield(2400, 1000, 0, 300, 0)
        with self.assertRaises(ValueError):
            cut_yield(2400, 1000, 600, -3, 0)

    # 刃の幅が負や数でない時は ValueError
    def test_bad_kerf_raises(self):
        with self.assertRaises(ValueError):
            cut_yield(2400, 1000, 600, 300, -1)
        with self.assertRaises(ValueError):
            cut_yield(2400, 1000, 600, 300, True)

    # 表示文に個数と残りが入る
    def test_display_contains_count_and_layout(self):
        r = cut_yield(2400, 1000, 600, 300, 0)
        self.assertIn("12 個", r["display"])
        self.assertIn("縦", r["display"])


class CutPlanTest(unittest.TestCase):
    # 部材ごとの必要数を最大個数で割って切り上げ、枚数を合計する
    def test_boards_per_part_are_summed(self):
        parts = [
            {"name": "側板", "length": 600, "width": 300, "qty": 10},
            {"name": "棚板", "length": 900, "width": 200, "qty": 5},
        ]
        r = cut_plan(2400, 1000, parts, 0)
        by_name = {item["name"]: item for item in r["items"]}
        self.assertEqual(by_name["側板"]["count_per_board"], 12)
        self.assertEqual(by_name["側板"]["boards"], 1)
        self.assertEqual(by_name["棚板"]["count_per_board"], 12)
        self.assertEqual(by_name["棚板"]["layout"], "横")
        self.assertEqual(by_name["棚板"]["boards"], 1)
        self.assertEqual(r["total_boards"], 2)

    # 必要数が個数をまたぐ時は切り上げる
    def test_rounds_up_boards(self):
        parts = [{"name": "脚", "length": 600, "width": 300, "qty": 13}]
        r = cut_plan(2400, 1000, parts, 0)
        self.assertEqual(r["items"][0]["boards"], 2)
        self.assertEqual(r["total_boards"], 2)

    # 数量 0 の部材は板を使わない
    def test_zero_qty_needs_no_board(self):
        parts = [{"name": "予備", "length": 600, "width": 300, "qty": 0}]
        r = cut_plan(2400, 1000, parts, 0)
        self.assertEqual(r["total_boards"], 0)

    # 板より大きい部材に必要数がある時は ValueError
    def test_oversized_part_with_qty_raises(self):
        parts = [{"name": "大板", "length": 3000, "width": 300, "qty": 1}]
        with self.assertRaises(ValueError):
            cut_plan(2400, 1000, parts, 0)

    # 概算であり、余りの配置を最適化していない旨が表示文と docstring にある
    def test_display_says_estimate(self):
        parts = [{"name": "脚", "length": 600, "width": 300, "qty": 1}]
        r = cut_plan(2400, 1000, parts, 0)
        self.assertIn("概算", r["display"])
        self.assertIn("最適化", r["display"])
        self.assertIn("1 枚", r["display"])

    # 数量や項目が不正な時は ValueError
    def test_bad_parts_raise(self):
        with self.assertRaises(ValueError):
            cut_plan(2400, 1000, [{"name": "脚", "length": 600, "width": 300}], 0)
        with self.assertRaises(ValueError):
            cut_plan(2400, 1000, [{"name": "脚", "length": 600, "width": 300, "qty": -1}], 0)
        with self.assertRaises(ValueError):
            cut_plan(2400, 1000, [{"name": "脚", "length": 600, "width": 300, "qty": 1.5}], 0)
        with self.assertRaises(ValueError):
            cut_plan(2400, 1000, "脚", 0)


if __name__ == "__main__":
    unittest.main()
