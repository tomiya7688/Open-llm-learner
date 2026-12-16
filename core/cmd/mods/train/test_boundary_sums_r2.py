# V4127 集計系（買い物リスト・勝敗・出席）の空入力と負の数の試験。外部通信はしない。
import unittest

import attendance_tally as at
import shopping_list as sl
import win_record as wr


# {"責務":{"SumsBoundaryTest":"集計系の関数が空入力と負の数を正しく扱うことを確かめる"}}
class SumsBoundaryTest(unittest.TestCase):
    # {"責務":{"test_shopping_empty_inputs":"買い物リストの空の列とレシピの空を、空の結果として返すことを確かめる"},
    #  "処理":["レシピの列が空、レシピが空の列の時に空の list を返すことを確かめる"],"引数":{},"戻り値":[]}
    def test_shopping_empty_inputs(self):
        self.assertEqual(sl.aggregate_shopping([]), [])
        self.assertEqual(sl.aggregate_shopping([[]]), [])

    # {"責務":{"test_shopping_zero_amount_kept":"分量が 0 の材料は拒否せず、分量 0 のまま残ることを確かめる"},
    #  "処理":["分量 0 の材料を一つ集計し、名前・単位・分量 0 が残ることを確かめる"],"引数":{},"戻り値":[]}
    def test_shopping_zero_amount_kept(self):
        got = sl.aggregate_shopping([[{"name": "塩", "amount": 0, "unit": "g"}]])
        self.assertEqual(got, [{"name": "塩", "amount": 0, "unit": "g"}])

    # {"責務":{"test_shopping_negative_amount_rejected":"負の分量は ValueError で拒否し、一部の集計も返さないことを確かめる"},
    #  "処理":["分量 -1 の材料を単独で拒否すること、正の分量と合わせても拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_shopping_negative_amount_rejected(self):
        with self.assertRaises(ValueError):
            sl.aggregate_shopping([[{"name": "砂糖", "amount": -1, "unit": "g"}]])
        with self.assertRaises(ValueError):
            sl.aggregate_shopping([
                [{"name": "砂糖", "amount": 3, "unit": "g"}],
                [{"name": "砂糖", "amount": -1, "unit": "g"}],
            ])

    # {"責務":{"test_win_empty_results":"勝敗の空の列で件数 0、勝率なし（None）、連勝 0 を返すことを確かめる"},
    #  "処理":["空の列の集計結果の全項目を比べる"],"引数":{},"戻り値":[]}
    def test_win_empty_results(self):
        self.assertEqual(wr.tally([]), {
            "games": 0, "wins": 0, "losses": 0, "draws": 0,
            "win_rate": None, "longest_win_streak": 0,
        })

    # {"責務":{"test_win_only_draws_has_no_rate":"引き分けだけの列は分母が 0 になり、勝率なしを返すことを確かめる"},
    #  "処理":["引き分け 2 件の集計で件数 2・勝率 None を確かめる"],"引数":{},"戻り値":[]}
    def test_win_only_draws_has_no_rate(self):
        got = wr.tally(["draw", "draw"])
        self.assertEqual(got["games"], 2)
        self.assertEqual(got["draws"], 2)
        self.assertIsNone(got["win_rate"])

    # {"責務":{"test_win_negative_or_unknown_rejected":"負の数や知らない語（数の -1 を含む）が ValueError になることを確かめる"},
    #  "処理":["数の -1、文字列の \"-1\"、列でない文字列を拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_win_negative_or_unknown_rejected(self):
        for bad in ([-1], ["-1"], ["win", -1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wr.tally(bad)
        with self.assertRaises(ValueError):
            wr.tally("win")

    # {"責務":{"test_attendance_empty_inputs":"出席の空の辞書と回の数 0 の参加者を、空の結果として返すことを確かめる"},
    #  "処理":["空の辞書で回の数 0・空の参加者、出欠の列が空の参加者で出席率 None を確かめる"],"引数":{},"戻り値":[]}
    def test_attendance_empty_inputs(self):
        self.assertEqual(at.tally({}), {"sessions": 0, "participants": {}, "per_session": []})
        self.assertEqual(at.tally({"A": []}), {
            "sessions": 0,
            "participants": {"A": {"attended": 0, "rate": None}},
            "per_session": [],
        })

    # {"責務":{"test_attendance_all_absent":"全部欠席の参加者は出席 0・出席率 0.0 になり、回ごとの人数も 0 になることを確かめる"},
    #  "処理":["x を 2 回並べた参加者の集計を確かめる"],"引数":{},"戻り値":[]}
    def test_attendance_all_absent(self):
        got = at.tally({"A": ["x", "x"]})
        self.assertEqual(got["participants"]["A"], {"attended": 0, "rate": 0.0})
        self.assertEqual(got["per_session"], [0, 0])

    # {"責務":{"test_attendance_negative_or_bad_marks_rejected":"負の数・文字列の数・列でない出欠を ValueError で拒否することを確かめる"},
    #  "処理":["出欠に -1 を入れる、出欠の列を文字列にするなどを拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_attendance_negative_or_bad_marks_rejected(self):
        with self.assertRaises(ValueError):
            at.tally({"A": [-1]})
        with self.assertRaises(ValueError):
            at.tally({"A": "o"})
        with self.assertRaises(ValueError):
            at.tally({"A": ["o", "x"], "B": ["o"]})


if __name__ == "__main__":
    unittest.main()
