# 補助機能の第十二陣の op（U3610〜U3617）の試験。各 op の正常系、型違いや部品の ValueError で trainer.InputError になること、LEARN_OPS と OPS の両方に名前があることを確かめる。
# {"責務":{"test_assist_ops4":"八つの op を部品の関数の結果と、学習の要求の許可リスト（LEARN_OPS）と登録（OPS）の両方で確かめる"},
#  "処理":["各 op を正しい要求で呼び、結果の値を確かめる","各 op に型違いか範囲外の要求を一件ずつ渡し、trainer.InputError になることを確かめる","LEARN_OPS と OPS の名前の一致を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops4  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

# 第十二陣の八つの op の名前
NAMES = (
    "utility_reading_list", "utility_frame_size", "utility_observation_log", "utility_proof_log",
    "utility_process_log", "utility_reorder_list", "utility_sales_period", "utility_order_slip",
)

# 正常系の要求（op の名前 → 要求）
NORMAL = {
    "utility_reading_list": {"text": "書名,著者\n本A,山田\n本A,山田\n本B,佐藤\n"},
    "utility_frame_size": {"work_w_mm": 200, "work_h_mm": 100, "mat_mm": 10, "face_mm": 5, "bar_mm": 1000},
    "utility_observation_log": {"rows": [["2026-01-01", "鳥", "晴"], ["2026-01-03", "鳥", "雨"]], "targets": ["鳥", "猫"]},
    "utility_proof_log": {"rows": [[2, "誤字", "open"], [1, "句読点", "done"]]},
    "utility_process_log": {"rows": [["設計", 30], ["実装", 70]]},
    "utility_reorder_list": {"rows": [["ねじ", 3, 10, 5]]},
    "utility_sales_period": {
        "rows": [["2026-01-02", "本店", 100], ["2025-12-02", "本店", 50]],
        "current": ["2026-01-01", "2026-01-31"],
        "previous": ["2025-12-01", "2025-12-31"],
    },
    "utility_order_slip": {"rows": [["A1", "2026-01-02", "りんご", 2], ["A2", "2026-01-02", "りんご", 3]]},
}

# 型違い・範囲外の要求（op の名前 → 誤った要求）。どれも trainer.InputError になる
BAD = {
    "utility_reading_list": {"text": 1},
    "utility_frame_size": {"work_w_mm": 0, "work_h_mm": 100, "mat_mm": 10, "face_mm": 5, "bar_mm": 1000},
    "utility_observation_log": {"rows": [["2026-02-30", "鳥", "晴"]], "targets": []},
    "utility_proof_log": {"rows": [[1, "誤字", "bad"]]},
    "utility_process_log": {"rows": []},
    "utility_reorder_list": {"rows": [["ねじ", 3, 10]]},
    "utility_sales_period": {
        "rows": [], "current": ["2026-01-31", "2026-01-01"], "previous": ["2025-12-01", "2025-12-31"],
    },
    "utility_order_slip": {"rows": [["A1", "2026-01-02", "りんご", 0]]},
}


class AssistOps4Test(unittest.TestCase):
    # {"責務":{"AssistOps4Test":"八つの op の正常系と、型違いの拒否と、名前の登録を確かめる"},"処理":["正常系の結果を部品と同じ値で確かめる","型違いの要求で InputError になることを確かめる","許可リストと登録の名前を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_registered_in_ops_and_learn_ops(self):
        # {"責務":{"test_registered_in_ops_and_learn_ops":"八つの名前が登録（OPS）と学習の許可リスト（LEARN_OPS）の両方にあることを確かめる"},"処理":["OPS の名前の集合を比べる","八つの名前が LEARN_OPS にあるかを見る"],"引数":{},"戻り値":{},"副作用":{}}
        self.assertEqual(set(assist_ops4.OPS), set(NAMES))
        for name in NAMES:
            with self.subTest(op=name):
                self.assertIn(name, serve_main.LEARN_OPS)

    def test_normal_calls(self):
        # {"責務":{"test_normal_calls":"各 op に正常系の要求を渡し、部品と同じ値が返ることを確かめる"},"処理":["各 op を正常系で呼ぶ","結果の主な値を期待する値と比べる"],"引数":{},"戻り値":{},"副作用":{}}
        for name in NAMES:
            with self.subTest(op=name):
                self.assertIsInstance(assist_ops4.OPS[name](NORMAL[name]), dict)
        reading = assist_ops4.utility_reading_list_op(NORMAL["utility_reading_list"])
        self.assertEqual(reading["duplicate_titles"], ["本A"])
        frame = assist_ops4.utility_frame_size_op(NORMAL["utility_frame_size"])
        self.assertEqual((frame["outer_w_mm"], frame["outer_h_mm"], frame["bars"]), (230, 130, 1))
        obs = assist_ops4.utility_observation_log_op(NORMAL["utility_observation_log"])
        self.assertEqual(obs["counts"]["鳥"], {"count": 2, "last": "2026-01-03"})
        self.assertEqual(obs["unobserved"], ["猫"])
        proof = assist_ops4.utility_proof_log_op(NORMAL["utility_proof_log"])
        self.assertEqual([e["line"] for e in proof["table"]], [1, 2])
        self.assertEqual([e["line"] for e in proof["open"]], [2])
        process = assist_ops4.utility_process_log_op(NORMAL["utility_process_log"])
        self.assertEqual(process["total_minutes"], 100)
        reorder = assist_ops4.utility_reorder_list_op(NORMAL["utility_reorder_list"])
        self.assertEqual(reorder["items"], [{"item": "ねじ", "stock": 3, "minimum": 10, "unit": 5, "order_qty": 10}])
        sales = assist_ops4.utility_sales_period_op(NORMAL["utility_sales_period"])
        self.assertEqual(sales["items"], [{"store": "本店", "current": 100, "previous": 50, "diff": 50}])
        slip = assist_ops4.utility_order_slip_op(NORMAL["utility_order_slip"])
        self.assertEqual(slip["totals"], [{"date": "2026-01-02", "item": "りんご", "qty": 5}])
        self.assertEqual(slip["duplicate_orders"], [])

    def test_bad_inputs_raise_input_error(self):
        # {"責務":{"test_bad_inputs_raise_input_error":"各 op に誤った要求を一件ずつ渡し、trainer.InputError になることを確かめる"},"処理":["op ごとに誤った要求を渡す","InputError が出ることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        for name in NAMES:
            with self.subTest(op=name):
                with self.assertRaises(trainer.InputError):
                    assist_ops4.OPS[name](BAD[name])


if __name__ == "__main__":
    unittest.main()
