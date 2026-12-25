"""agent_task_state の単体試験です。"""

import unittest

from agent_task_state import finish, new_task, pause, resume, start, step


class TestNewTask(unittest.TestCase):
    # 作業の初期化に関する試験です。

    def test_new_task_initial_state(self):
        # 初期状態は created で、使用量と履歴は空である
        task = new_task("試験", 5)
        self.assertEqual(task["state"], "created")
        self.assertEqual(task["used_steps"], 0)
        self.assertEqual(task["history"], [])
        self.assertEqual(task["budget_steps"], 5)

    def test_new_task_rejects_bool_budget(self):
        # bool の予算は整数として扱わずエラーにする
        with self.assertRaises(ValueError):
            new_task("試験", True)

    def test_new_task_rejects_negative_budget(self):
        # 負の予算はエラーにする
        with self.assertRaises(ValueError):
            new_task("試験", -1)

    def test_new_task_rejects_empty_name(self):
        # 空の作業名はエラーにする
        with self.assertRaises(ValueError):
            new_task("", 3)

    def test_new_task_rejects_non_str_name(self):
        # 文字列でない作業名はエラーにする
        with self.assertRaises(ValueError):
            new_task(12, 3)


class TestTransitions(unittest.TestCase):
    # 状態遷移に関する試験です。

    def test_start_moves_to_running(self):
        # created から running へ遷移し、履歴に記録される
        task = start(new_task("試験", 3))
        self.assertEqual(task["state"], "running")
        self.assertEqual(task["history"], [("created", "running")])

    def test_start_twice_is_error(self):
        # 開始済みの作業をもう一度開始するとエラーになる
        task = start(new_task("試験", 3))
        with self.assertRaises(ValueError):
            start(task)

    def test_step_requires_running(self):
        # created の作業では step できない
        with self.assertRaises(ValueError):
            step(new_task("試験", 3), 1)

    def test_step_adds_cost(self):
        # step は使用量にコストを加算する
        task = step(start(new_task("試験", 10)), 3)
        self.assertEqual(task["used_steps"], 3)
        self.assertEqual(task["state"], "running")

    def test_step_at_exact_budget_stays_running(self):
        # 使用量が予算ちょうどなら over_budget にはならない
        task = step(start(new_task("試験", 4)), 4)
        self.assertEqual(task["used_steps"], 4)
        self.assertEqual(task["state"], "running")

    def test_step_over_budget_sets_over_budget(self):
        # 使用量が予算を超えると over_budget になる
        task = step(start(new_task("試験", 4)), 5)
        self.assertEqual(task["state"], "over_budget")
        self.assertEqual(task["history"][-1], ("running", "over_budget"))

    def test_step_rejects_bool_cost(self):
        # bool のコストはエラーにする
        task = start(new_task("試験", 4))
        with self.assertRaises(ValueError):
            step(task, False)

    def test_step_rejects_negative_cost(self):
        # 負のコストはエラーにする
        task = start(new_task("試験", 4))
        with self.assertRaises(ValueError):
            step(task, -2)

    def test_pause_running_to_paused(self):
        # running は paused へ遷移できる
        task = pause(start(new_task("試験", 4)))
        self.assertEqual(task["state"], "paused")

    def test_pause_created_is_error(self):
        # created の作業は pause できない
        with self.assertRaises(ValueError):
            pause(new_task("試験", 4))

    def test_pause_then_step_is_error(self):
        # 一時停止中は step できない
        task = pause(start(new_task("試験", 4)))
        with self.assertRaises(ValueError):
            step(task, 1)

    def test_resume_paused_to_running(self):
        # paused は running へ戻り、使用量は保たれる
        task = step(start(new_task("試験", 9)), 2)
        resumed = resume(pause(task))
        self.assertEqual(resumed["state"], "running")
        self.assertEqual(resumed["used_steps"], 2)

    def test_resume_running_is_error(self):
        # running の作業は resume できない
        with self.assertRaises(ValueError):
            resume(start(new_task("試験", 4)))

    def test_resume_over_budget_stays_over_budget(self):
        # 予算超過の作業は resume しても over_budget のまま
        over = step(start(new_task("試験", 1)), 2)
        resumed = resume(over)
        self.assertEqual(resumed["state"], "over_budget")

    def test_finish_ok_is_done(self):
        # 成功の終了は done になる
        task = finish(start(new_task("試験", 4)), True)
        self.assertEqual(task["state"], "done")

    def test_finish_failure_is_failed(self):
        # 失敗の終了は failed になる
        task = finish(pause(start(new_task("試験", 4))), False)
        self.assertEqual(task["state"], "failed")

    def test_finish_requires_bool(self):
        # ok が bool でなければエラーにする
        with self.assertRaises(ValueError):
            finish(start(new_task("試験", 4)), 1)

    def test_finish_over_budget_is_error(self):
        # 予算超過の作業は finish できない
        over = step(start(new_task("試験", 1)), 2)
        with self.assertRaises(ValueError):
            finish(over, True)

    def test_done_cannot_be_resumed(self):
        # 終了済みの作業は再開できない
        done = finish(start(new_task("試験", 4)), True)
        with self.assertRaises(ValueError):
            resume(done)


class TestImmutabilityAndValidation(unittest.TestCase):
    # 入力の不変性と型検査に関する試験です。

    def test_input_is_not_mutated(self):
        # 元の dict と履歴は変更されない
        original = start(new_task("試験", 4))
        before_history = list(original["history"])
        step(original, 1)
        self.assertEqual(original["state"], "running")
        self.assertEqual(original["used_steps"], 0)
        self.assertEqual(original["history"], before_history)

    def test_history_records_each_step(self):
        # step ごとに履歴が1件ずつ追加される
        task = start(new_task("試験", 9))
        task = step(step(task, 1), 1)
        self.assertEqual(len(task["history"]), 3)

    def test_non_dict_task_is_error(self):
        # dict でない作業はエラーにする
        with self.assertRaises(ValueError):
            step("不正", 1)

    def test_missing_key_is_error(self):
        # 必須キーが欠けた作業はエラーにする
        with self.assertRaises(ValueError):
            pause({"state": "running"})

    def test_unknown_state_is_error(self):
        # 未知の状態の作業はエラーにする
        task = new_task("試験", 3)
        task["state"] = "unknown"
        with self.assertRaises(ValueError):
            start(task)


if __name__ == "__main__":
    unittest.main()
