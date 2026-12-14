#!/usr/bin/env python3
# 得点の集計と順位付け（score_tools）の試験。合計・平均の丸め・空・負・名前の重複・同点の順位を確かめる（U2307）。
# {"責務":{"ScoreToolsTest":"集計の値と丸め、入力の拒否、同点の順位、名前の重複を確かめる"},
#  "処理":["集計の各値と要約の文字列を見る","平均の四捨五入（ROUND_HALF_UP）を見る","空・負・非数の拒否を見る","同点の順位（1224 方式）と名前の重複の拒否を見る"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_tools  # noqa: E402


# {"責務":{"ScoreToolsTest":"score_tools の集計と順位付けを確かめる"},"処理":["各関数の正常系と拒否系を試す"],"引数":[],"戻り値":[]}
class ScoreToolsTest(unittest.TestCase):

    # {"責務":{"test_summarize_basic_values":"合計・平均・最高・最低・件数を確かめる"},"処理":["3 件の得点を集計する","各値を比べる"],"引数":[],"戻り値":[]}
    def test_summarize_basic_values(self):
        result = score_tools.summarize_scores([70, 90, 80])
        self.assertEqual(result["total"], Decimal("240"))
        self.assertEqual(result["mean"], Decimal("80.00"))
        self.assertEqual(result["max"], Decimal("90"))
        self.assertEqual(result["min"], Decimal("70"))
        self.assertEqual(result["count"], 3)

    # {"責務":{"test_summarize_display_is_one_japanese_line":"要約の文字列が1行で値を含むことを確かめる"},"処理":["display を取り出す","改行がないことと値が入ることを見る"],"引数":[],"戻り値":[]}
    def test_summarize_display_is_one_japanese_line(self):
        display = score_tools.summarize_scores([1, 2])["display"]
        self.assertNotIn("\n", display)
        self.assertIn("件数2", display)
        self.assertIn("平均1.50", display)

    # {"責務":{"test_mean_rounds_half_up_at_second_decimal":"平均の四捨五入が ROUND_HALF_UP であることを確かめる"},"処理":["0.125 は 0.13 になる（偶数丸めなら 0.12）","1/3 は 0.33 になる","5/3 は 1.67 になる"],"引数":[],"戻り値":[]}
    def test_mean_rounds_half_up_at_second_decimal(self):
        self.assertEqual(score_tools.summarize_scores([0] * 7 + [1])["mean"], Decimal("0.13"))
        self.assertEqual(score_tools.summarize_scores([0, 0, 1])["mean"], Decimal("0.33"))
        self.assertEqual(score_tools.summarize_scores([1, 2, 2])["mean"], Decimal("1.67"))

    # {"責務":{"test_float_scores_are_exact":"float の 0.1 と 0.2 が二進の誤差なしで合計されることを確かめる"},"処理":["0.1 と 0.2 を集計する","合計が 0.3 と等しいことを見る"],"引数":[],"戻り値":[]}
    def test_float_scores_are_exact(self):
        result = score_tools.summarize_scores([0.1, 0.2])
        self.assertEqual(result["total"], Decimal("0.3"))

    # {"責務":{"test_empty_scores_raise_value_error":"空の得点が ValueError になることを確かめる"},"処理":["空のリストを渡す","ValueError を見る"],"引数":[],"戻り値":[]}
    def test_empty_scores_raise_value_error(self):
        with self.assertRaises(ValueError):
            score_tools.summarize_scores([])

    # {"責務":{"test_negative_score_raises_value_error":"負の得点が ValueError になることを確かめる"},"処理":["負の値を含むリストを渡す","ValueError を見る"],"引数":[],"戻り値":[]}
    def test_negative_score_raises_value_error(self):
        with self.assertRaises(ValueError):
            score_tools.summarize_scores([10, -1])

    # {"責務":{"test_non_numeric_score_raises_type_error":"文字列や bool の得点が TypeError になることを確かめる"},"処理":["文字列を渡す","bool を渡す","TypeError を見る"],"引数":[],"戻り値":[]}
    def test_non_numeric_score_raises_type_error(self):
        with self.assertRaises(TypeError):
            score_tools.summarize_scores(["90"])
        with self.assertRaises(TypeError):
            score_tools.summarize_scores([True])

    # {"責務":{"test_ties_share_rank_with_1224_method":"同点は同順位で、次の順位が飛ぶことを確かめる"},"処理":["90 点が 2 人いる順位を作る","1, 1, 3, 4 になることを見る"],"引数":[],"戻り値":[]}
    def test_ties_share_rank_with_1224_method(self):
        players = [
            {"name": "太郎", "score": 90},
            {"name": "花子", "score": 80},
            {"name": "次郎", "score": 90},
            {"name": "三郎", "score": 70},
        ]
        ranking = score_tools.rank_players(players)
        self.assertEqual([r["rank"] for r in ranking], [1, 1, 3, 4])
        self.assertEqual([r["name"] for r in ranking], ["太郎", "次郎", "花子", "三郎"])

    # {"責務":{"test_int_and_float_equal_scores_tie":"90 と 90.0 が同点として同順位になることを確かめる"},"処理":["int と float の同値を並べる","同じ順位になることを見る"],"引数":[],"戻り値":[]}
    def test_int_and_float_equal_scores_tie(self):
        ranking = score_tools.rank_players([{"name": "a", "score": 90}, {"name": "b", "score": 90.0}])
        self.assertEqual([r["rank"] for r in ranking], [1, 1])

    # {"責務":{"test_duplicate_name_raises_value_error":"名前が重複すると ValueError になることを確かめる"},"処理":["同じ名前の選手を2人渡す","ValueError を見る"],"引数":[],"戻り値":[]}
    def test_duplicate_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            score_tools.rank_players([{"name": "太郎", "score": 1}, {"name": "太郎", "score": 2}])

    # {"責務":{"test_empty_players_gives_empty_ranking":"選手が空のとき空の順位が返ることを確かめる"},"処理":["空のリストを渡す","空の結果を見る"],"引数":[],"戻り値":[]}
    def test_empty_players_gives_empty_ranking(self):
        self.assertEqual(score_tools.rank_players([]), [])


if __name__ == "__main__":
    unittest.main()
