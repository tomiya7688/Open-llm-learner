# 補助機能の第十一陣の op（U3601〜U3609）の試験。各 op の正常系、型違いや部品の ValueError で trainer.InputError になること、LEARN_OPS と OPS の両方に名前があることを確かめる。
# {"責務":{"test_assist_ops3":"九つの op を部品の関数の結果と、学習の要求の許可リスト（LEARN_OPS）と登録（OPS）の両方で確かめる"},
#  "処理":["各 op を正しい要求で呼び、結果の値を確かめる","各 op に型違いか範囲外の要求を一件ずつ渡し、trainer.InputError になることを確かめる","LEARN_OPS と OPS の名前の一致を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops3  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

# 第十一陣の九つの op の名前
NAMES = (
    "utility_win_record", "utility_wind", "utility_attendance", "utility_period_span", "utility_setlist",
    "utility_serial", "utility_yield", "utility_sport_pace", "utility_repair_log",
)

# 正常系の要求（op の名前 → 要求）
NORMAL = {
    "utility_win_record": {"results": ["win", "win", "loss", "draw"]},
    "utility_wind": {"deg": 90, "ms": 5},
    "utility_attendance": {"records": {"A": ["o", "x"], "B": ["o", "o"]}},
    "utility_period_span": {"start": "2024-01-05", "end": "2024-03-01"},
    "utility_setlist": {"songs": [["A", "春", 3], ["B", "冬", 4], ["C", "春", 2]]},
    "utility_serial": {"items": ["A-0001", "A-0002", "A-0004"], "width": 4},
    "utility_yield": {"items": [[100, 80], [50, 40]]},
    "utility_sport_pace": {"rows": [{"date": "2026-01-05", "event": "走", "minutes": 10, "meters": 1000}]},
    "utility_repair_log": {
        "rows": [{"date": "2026-01-01", "target": "機械", "content": "修理", "cost": 1000, "warranty_until": "2026-02-01"}],
        "as_of": "2026-01-15",
    },
}

# 型違い・範囲外の要求（op の名前 → 誤った要求）。どれも trainer.InputError になる
BAD = {
    "utility_win_record": {"results": "win"},
    "utility_wind": {"deg": 400, "ms": 1},
    "utility_attendance": {"records": []},
    "utility_period_span": {"start": "2024-02-30", "end": "2024-03-01"},
    "utility_setlist": {"songs": [["A", "春", 1.5]]},
    "utility_serial": {"items": ["A-0001"], "width": "4"},
    "utility_yield": {"items": [[0, 5]]},
    "utility_sport_pace": {"rows": "x"},
    "utility_repair_log": {"rows": [], "as_of": 20260115},
}


class AssistOps3Test(unittest.TestCase):
    # {"責務":{"AssistOps3Test":"九つの op の正常系と、型違いの拒否と、名前の登録を確かめる"},"処理":["正常系の結果を部品と同じ値で確かめる","型違いの要求で InputError になることを確かめる","許可リストと登録の名前を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_registered_in_ops_and_learn_ops(self):
        # {"責務":{"test_registered_in_ops_and_learn_ops":"九つの名前が登録（OPS）と学習の許可リスト（LEARN_OPS）の両方にあることを確かめる"},"処理":["OPS の名前の集合を比べる","九つの名前が LEARN_OPS にあるかを見る"],"引数":{},"戻り値":{},"副作用":{}}
        self.assertTrue(set(NAMES) <= set(assist_ops3.OPS))
        for name in NAMES:
            with self.subTest(op=name):
                self.assertIn(name, serve_main.LEARN_OPS)

    def test_normal_calls(self):
        # {"責務":{"test_normal_calls":"各 op に正常系の要求を一件ずつ渡し、部品と同じ値が返ることを確かめる"},"処理":["勝敗・風・出席・期間・曲目・番号・歩留まり・練習・修理の順に呼ぶ","結果の主な値を期待する値と比べる"],"引数":{},"戻り値":{},"副作用":{}}
        for name in NAMES:
            with self.subTest(op=name):
                self.assertIsInstance(assist_ops3.OPS[name](NORMAL[name]), dict)
        win = assist_ops3.utility_win_record_op(NORMAL["utility_win_record"])
        self.assertEqual((win["games"], win["wins"], win["draws"], win["win_rate"]), (4, 2, 1, 66.7))
        wind = assist_ops3.utility_wind_op(NORMAL["utility_wind"])
        self.assertEqual(wind, {"direction": "E", "beaufort": 3})
        att = assist_ops3.utility_attendance_op(NORMAL["utility_attendance"])
        self.assertEqual(att["per_session"], [2, 1])
        span = assist_ops3.utility_period_span_op(NORMAL["utility_period_span"])
        self.assertEqual(span["days"], 56)
        setlist = assist_ops3.utility_setlist_op(NORMAL["utility_setlist"])
        self.assertEqual([s["title"] for s in setlist["songs"]], ["A", "C", "B"])
        self.assertEqual(setlist["total_minutes"], 9)
        serial = assist_ops3.utility_serial_op(NORMAL["utility_serial"])
        self.assertEqual((serial["gaps"], serial["next"], serial["duplicates"]), (["A-0003"], "A-0003", []))
        yld = assist_ops3.utility_yield_op(NORMAL["utility_yield"])
        self.assertEqual((yld["yield_percent"], yld["total_input"]), (80.0, 150))
        pace = assist_ops3.utility_sport_pace_op(NORMAL["utility_sport_pace"])
        self.assertEqual(pace["by_event"]["走"]["pace_min_per_100m"], 1.0)
        repair = assist_ops3.utility_repair_log_op(NORMAL["utility_repair_log"])
        self.assertEqual(repair["warranty"]["expiring_soon"][0]["days_left"], 17)

    def test_bad_inputs_raise_input_error(self):
        # {"責務":{"test_bad_inputs_raise_input_error":"各 op に誤った要求を一件ずつ渡し、trainer.InputError になることを確かめる"},"処理":["op ごとに誤った要求を渡す","InputError が出ることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        for name in NAMES:
            with self.subTest(op=name):
                with self.assertRaises(trainer.InputError):
                    assist_ops3.OPS[name](BAD[name])


if __name__ == "__main__":
    unittest.main()
