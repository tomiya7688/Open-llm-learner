"""assist_ops_issue_ah の単体試験です。"""

import unittest

from agent_task_state import new_task
from assist_ops_issue_ah import OPS, run_task_apply


class TestRunTaskApply(unittest.TestCase):
    # イベント列の適用に関する試験です。

    def test_ops_registers_apply(self):
        # OPS に utility_task_apply が登録されている
        self.assertIs(OPS["utility_task_apply"], run_task_apply)

    def test_applies_events_in_order(self):
        # step・pause・resume・finish を順に適用し、最終状態を返す
        events = [
            {"op": "step", "cost": 2},
            {"op": "pause"},
            {"op": "resume"},
            {"op": "finish", "ok": True},
        ]
        result = run_task_apply({"task": new_task("試験", 5), "events": events})
        self.assertEqual(result["task"]["state"], "done")
        self.assertEqual(result["task"]["used_steps"], 2)

    def test_created_task_is_started_first(self):
        # created の作業は最初のイベントの前に開始される
        result = run_task_apply({"task": new_task("試験", 5), "events": [{"op": "step", "cost": 1}]})
        self.assertEqual(result["task"]["state"], "running")
        self.assertEqual(result["task"]["history"][0], ("created", "running"))

    def test_budget_exceeded_stops_task(self):
        # 予算超過のイベントで over_budget になり、以降の resume で再開しない
        events = [{"op": "step", "cost": 9}, {"op": "resume"}]
        result = run_task_apply({"task": new_task("試験", 3), "events": events})
        self.assertEqual(result["task"]["state"], "over_budget")

    def test_params_not_dict_is_type_error(self):
        # params が dict でなければ TypeError にする
        with self.assertRaises(TypeError):
            run_task_apply([])

    def test_missing_task_key_is_value_error(self):
        # task が欠けている場合は ValueError にする
        with self.assertRaises(ValueError):
            run_task_apply({"events": []})

    def test_missing_events_key_is_value_error(self):
        # events が欠けている場合は ValueError にする
        with self.assertRaises(ValueError):
            run_task_apply({"task": new_task("試験", 3)})

    def test_unknown_op_is_value_error(self):
        # 未知の op は ValueError にする
        with self.assertRaises(ValueError):
            run_task_apply({"task": new_task("試験", 3), "events": [{"op": "launch"}]})

    def test_step_without_cost_is_value_error(self):
        # step に cost がない場合は ValueError にする
        with self.assertRaises(ValueError):
            run_task_apply({"task": new_task("試験", 3), "events": [{"op": "step"}]})


if __name__ == "__main__":
    unittest.main()
