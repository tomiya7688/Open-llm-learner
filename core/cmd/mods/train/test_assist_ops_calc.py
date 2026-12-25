# assist_ops_calc の試験。4 件の計算操作の規格（dict の入力・dict の出力・型と欠落の誤り）と、登録の名前を確かめる
import unittest

import assist_ops_calc


class TestCalcOpsRegistry(unittest.TestCase):
    # {"責務":"登録の名前が固定の 4 件であることを確かめる","処理":["OPS の鍵を並べて比べる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_names_are_fixed(self):
        self.assertEqual(
            sorted(assist_ops_calc.OPS.keys()),
            sorted([
                "utility_horse_weight",
                "utility_journal_balance",
                "utility_guard_shift",
                "utility_visit_schedule",
            ]),
        )


class TestHorseWeightOp(unittest.TestCase):
    # {"責務":"馬の体重換算の操作の規格を確かめる","処理":["正しい入力で結果の dict が返ることを確かめる","dict 以外と欠落の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_happy_path(self):
        out = assist_ops_calc.run_horse_weight({"value": 1, "from": "kan", "to": "kg"})
        self.assertEqual(out, {"result": "3.750"})

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_calc.run_horse_weight([1, 2])

    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_calc.run_horse_weight({"value": 1, "from": "kan"})


class TestJournalBalanceOp(unittest.TestCase):
    # {"責務":"仕訳の貸借一致の操作の規格を確かめる","処理":["貸借が一致する入力で balanced が真になることを確かめる","dict 以外と欠落の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_happy_path_balanced(self):
        out = assist_ops_calc.run_journal_balance({"lines": [
            {"side": "debit", "amount": "100"},
            {"side": "credit", "amount": "100"},
        ]})
        self.assertIn("result", out)
        self.assertTrue(out["result"]["balanced"])

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_calc.run_journal_balance(["debit"])

    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_calc.run_journal_balance({})


class TestGuardShiftOp(unittest.TestCase):
    # {"責務":"警備の勤務計算の操作の規格を確かめる","処理":["lengths と overlaps の正しい入力で結果が返ることを確かめる","dict 以外・欠落・mode の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_happy_path_lengths(self):
        out = assist_ops_calc.run_guard_shift({
            "shifts": [{"name": "A", "start": 480, "end": 720}],
            "mode": "lengths",
        })
        self.assertEqual(out, {"result": [{"name": "A", "minutes": 240}]})

    def test_happy_path_overlaps(self):
        out = assist_ops_calc.run_guard_shift({
            "shifts": [
                {"name": "A", "start": 480, "end": 720},
                {"name": "B", "start": 600, "end": 800},
            ],
            "mode": "overlaps",
        })
        self.assertIn("result", out)
        self.assertEqual(len(out["result"]), 1)

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_calc.run_guard_shift([])

    def test_missing_key_or_bad_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_calc.run_guard_shift({"mode": "lengths"})
        with self.assertRaises(ValueError):
            assist_ops_calc.run_guard_shift({"shifts": [], "mode": "unknown"})


class TestVisitScheduleOp(unittest.TestCase):
    # {"責務":"見守りの訪問予定の操作の規格を確かめる","処理":["arrange・conflicts・gaps の正しい入力で結果が返ることを確かめる","dict 以外・欠落・mode の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    VISITS = [
        {"name": "A", "start": 540, "end": 600},
        {"name": "B", "start": 570, "end": 630},
    ]

    def test_happy_path_arrange(self):
        out = assist_ops_calc.run_visit_schedule({"visits": self.VISITS, "mode": "arrange"})
        self.assertIn("result", out)
        self.assertEqual(len(out["result"]), 2)

    def test_happy_path_conflicts_and_gaps(self):
        conflicts = assist_ops_calc.run_visit_schedule({"visits": self.VISITS, "mode": "conflicts"})
        self.assertIn("result", conflicts)
        gaps = assist_ops_calc.run_visit_schedule({"visits": self.VISITS, "mode": "gaps"})
        self.assertIn("result", gaps)

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_calc.run_visit_schedule(self.VISITS)

    def test_missing_key_or_bad_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_calc.run_visit_schedule({"mode": "gaps"})
        with self.assertRaises(ValueError):
            assist_ops_calc.run_visit_schedule({"visits": self.VISITS, "mode": "unknown"})


if __name__ == "__main__":
    unittest.main()
