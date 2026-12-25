# assist_ops_issue_f の OPS 辞書と、2 つの補助操作の入力検査を確かめる試験（Issue #142）。
# {"責務":{"module":"assist_ops_issue_f の OPS 対応表と run_distill_mix・run_capacity_schedule の結果・エラーを unittest で確かめる"}}
import unittest

from assist_ops_issue_f import OPS, run_capacity_schedule, run_distill_mix


# {"責務":"OPS の対応表と補助操作の戻り値・エラーを確かめる試験群","処理":["対応表に 2 つの名前があることを確かめる","蒸留割合・可変容量の結果を確かめる","欠けたキーと型違いを拒否することを確かめる"]}
class AssistOpsIssueFTest(unittest.TestCase):
    # OPS には 2 つの補助操作名が対応付けられている
    def test_ops_registry_keys(self):
        self.assertEqual(set(OPS.keys()), {"utility_distill_mix", "utility_capacity_schedule"})
        self.assertIs(OPS["utility_distill_mix"], run_distill_mix)
        self.assertIs(OPS["utility_capacity_schedule"], run_capacity_schedule)

    # teacher_first を省略すると教師優先（1.0 から 0.0）として計算される
    def test_distill_mix_default_teacher_first(self):
        self.assertEqual(run_distill_mix({"step": 0, "total_steps": 4}), {"mix": 1.0})
        self.assertEqual(run_distill_mix({"step": 4, "total_steps": 4}), {"mix": 0.0})

    # teacher_first を False にすると逆向きの割合を返す
    def test_distill_mix_reversed(self):
        self.assertEqual(run_distill_mix({"step": 1, "total_steps": 4, "teacher_first": False}), {"mix": 0.25})

    # 可変容量の操作は widths の list を返す
    def test_capacity_schedule_result(self):
        self.assertEqual(
            run_capacity_schedule({"total_steps": 4, "min_width": 1, "max_width": 4}),
            {"widths": [1, 2, 3, 4]},
        )

    # params が dict でなければ TypeError になる
    def test_non_dict_params_rejected(self):
        with self.assertRaises(TypeError):
            run_distill_mix([0, 4])
        with self.assertRaises(TypeError):
            run_capacity_schedule(None)

    # 必須キーが欠けていれば日本語の ValueError になる
    def test_missing_keys_rejected(self):
        with self.assertRaisesRegex(ValueError, "必須キー"):
            run_distill_mix({"step": 1})
        with self.assertRaisesRegex(ValueError, "必須キー"):
            run_capacity_schedule({"total_steps": 4, "min_width": 1})

    # 下位の計算関数の条件違反は ValueError として伝わる
    def test_invalid_values_propagate_value_error(self):
        with self.assertRaises(ValueError):
            run_distill_mix({"step": 9, "total_steps": 4})
        with self.assertRaises(ValueError):
            run_capacity_schedule({"total_steps": 4, "min_width": 0, "max_width": 4})


if __name__ == "__main__":
    unittest.main()
