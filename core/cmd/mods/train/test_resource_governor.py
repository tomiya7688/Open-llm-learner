# resource_governor の判定関数の試験。標準ライブラリの unittest のみを使う。
import unittest

import resource_governor


# {"責務":"資源の判定関数 decide の振る舞いを確かめる試験の集まり",
#  "処理":["収まる時の実行、収まらない時の待機を確かめる","予約と優先度の順序を確かめる","退避の理由と型の検査を確かめる"],
#  "引数":{},
#  "戻り値":"なし（unittest が結果を表示する）",
#  "副作用":"なし",
#  "エラー":"試験が失敗した時は unittest が報告する"}
class ResourceGovernorTest(unittest.TestCase):

    # {"責務":"試験用の予算の辞書を作る",
    #  "処理":["既定の値を入れた辞書を返す"],
    #  "引数":{"**over":"既定値を上書きする項目"},
    #  "戻り値":"予算の辞書",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def budget(self, **over):
        base = {"vram_mb": 1000, "ram_mb": 2000, "reserve_vram_mb": 0, "reserve_ram_mb": 0}
        base.update(over)
        return base

    # {"責務":"試験用のタスクの辞書を作る",
    #  "処理":["項目を入れた辞書を返す"],
    #  "引数":{"name":"名前","priority":"優先度","vram":"VRAM の MB","ram":"RAM の MB","running":"実行中かどうか"},
    #  "戻り値":"タスクの辞書",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def task(self, name, priority=5, vram=100, ram=100, running=False):
        return {"name": name, "priority": priority, "vram_mb": vram, "ram_mb": ram, "running": running}

    # {"責務":"全てのタスクが収まる時は全て実行されることを確かめる",
    #  "処理":["二つの小さいタスクを判定する","両方が run に入ることを確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_all_fit_runs_all(self):
        result = resource_governor.decide([self.task("a"), self.task("b")], self.budget())
        self.assertEqual(sorted(result["run"]), ["a", "b"])
        self.assertEqual(result["pause"], [])

    # {"責務":"VRAM が足りないタスクが待機になることを確かめる",
    #  "処理":["VRAM が予算を超えるタスクを判定する","pause と理由を確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_vram_shortage_pauses_task(self):
        result = resource_governor.decide([self.task("big", vram=2000)], self.budget())
        self.assertEqual(result["run"], [])
        self.assertEqual(result["pause"], ["big"])
        self.assertEqual(result["reason"]["big"], "資源が足りない")

    # {"責務":"RAM が足りないタスクが待機になることを確かめる",
    #  "処理":["RAM が予算を超えるタスクを判定する","pause と理由を確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_ram_shortage_pauses_task(self):
        result = resource_governor.decide([self.task("big", ram=3000)], self.budget())
        self.assertEqual(result["pause"], ["big"])
        self.assertEqual(result["reason"]["big"], "資源が足りない")

    # {"責務":"予約が使える量から引かれることを確かめる",
    #  "処理":["予約の分だけ残りが減る予算で判定する","予約を超えるタスクが待機になることを確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_reserve_is_subtracted(self):
        budget = self.budget(reserve_vram_mb=900)
        result = resource_governor.decide([self.task("a", vram=200)], budget)
        self.assertEqual(result["pause"], ["a"])
        result = resource_governor.decide([self.task("a", vram=100)], budget)
        self.assertEqual(result["run"], ["a"])

    # {"責務":"予約が予算より大きくても使える量が負にならないことを確かめる",
    #  "処理":["予約が予算より大きい予算で 0 のタスクを判定する"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_reserve_larger_than_budget_clamps_to_zero(self):
        budget = self.budget(vram_mb=100, reserve_vram_mb=500)
        result = resource_governor.decide([self.task("zero", vram=0, ram=0)], budget)
        self.assertEqual(result["run"], ["zero"])
        result = resource_governor.decide([self.task("a", vram=1)], budget)
        self.assertEqual(result["pause"], ["a"])

    # {"責務":"優先度の高いものが先に予約されることを確かめる",
    #  "処理":["同じ資源を取り合う二つのタスクを判定する","優先度の高い方が run に入ることを確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_higher_priority_is_admitted_first(self):
        tasks = [self.task("low", priority=1, vram=800), self.task("high", priority=9, vram=800)]
        result = resource_governor.decide(tasks, self.budget())
        self.assertEqual(result["run"], ["high"])
        self.assertEqual(result["pause"], ["low"])

    # {"責務":"同じ優先度では名前の昇順で判定されることを確かめる",
    #  "処理":["同じ優先度で取り合う二つのタスクを判定する","名前が先の方が run に入ることを確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_same_priority_orders_by_name(self):
        tasks = [self.task("zeta", vram=800), self.task("alpha", vram=800)]
        result = resource_governor.decide(tasks, self.budget())
        self.assertEqual(result["run"], ["alpha"])
        self.assertEqual(result["pause"], ["zeta"])

    # {"責務":"run と pause の並びが優先度の順になることを確かめる",
    #  "処理":["三つのタスクを判定する","run と pause の順を確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_output_lists_follow_sorted_order(self):
        tasks = [self.task("c", priority=1), self.task("a", priority=9), self.task("b", priority=9)]
        result = resource_governor.decide(tasks, self.budget())
        self.assertEqual(result["run"], ["a", "b", "c"])

    # {"責務":"実行中で収まらないタスクが退避の理由になることを確かめる",
    #  "処理":["実行中で予算を超えるタスクを判定する","理由が優先度の低い退避になることを確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_running_task_that_does_not_fit_is_evicted_with_reason(self):
        tasks = [self.task("high", priority=9, vram=800), self.task("run", priority=1, vram=800, running=True)]
        result = resource_governor.decide(tasks, self.budget())
        self.assertEqual(result["run"], ["high"])
        self.assertEqual(result["pause"], ["run"])
        self.assertEqual(result["reason"]["run"], "優先度が低く退避")

    # {"責務":"実行中の高優先度タスクは止められず残ることを確かめる",
    #  "処理":["実行中の高優先度と待機の低優先度を判定する","高優先度が run に残ることを確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_running_high_priority_task_is_kept(self):
        tasks = [self.task("hi", priority=8, vram=900, running=True), self.task("lo", priority=2, vram=900)]
        result = resource_governor.decide(tasks, self.budget())
        self.assertEqual(result["run"], ["hi"])
        self.assertEqual(result["reason"]["lo"], "資源が足りない")

    # {"責務":"待機中の高優先度タスクは、実行中の低優先度タスクと区別されることを確かめる",
    #  "処理":["待機中の高優先度と実行中の低優先度を判定する","待機の理由が足りないになることを確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_waiting_high_priority_has_shortage_reason(self):
        tasks = [
            self.task("wait", priority=9, vram=1200),
            self.task("hi", priority=5, vram=600),
            self.task("run", priority=1, vram=600, running=True),
        ]
        result = resource_governor.decide(tasks, self.budget())
        self.assertEqual(result["reason"]["wait"], "資源が足りない")
        self.assertEqual(result["reason"]["hi"], "資源に収まるため実行")
        self.assertEqual(result["reason"]["run"], "優先度が低く退避")

    # {"責務":"空のタスク list が空の結果になることを確かめる",
    #  "処理":["タスクが無い時に判定する","run と pause が空であることを確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_empty_tasks_gives_empty_result(self):
        result = resource_governor.decide([], self.budget())
        self.assertEqual(result, {"run": [], "pause": [], "reason": {}})

    # {"責務":"入力の辞書が書き換えられないことを確かめる",
    #  "処理":["判定の前後でタスクを比べる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_input_is_not_mutated(self):
        tasks = [self.task("b", priority=1), self.task("a", priority=9)]
        before = [dict(t) for t in tasks]
        resource_governor.decide(tasks, self.budget())
        self.assertEqual(tasks, before)

    # {"責務":"名前の重複が ValueError になることを確かめる",
    #  "処理":["同じ名前の二つのタスクを判定する"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_duplicate_names_raise(self):
        with self.assertRaises(ValueError):
            resource_governor.decide([self.task("x"), self.task("x")], self.budget())

    # {"責務":"予算が辞書でない時に ValueError になることを確かめる",
    #  "処理":["予算に list を渡す"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_budget_not_dict_raises(self):
        with self.assertRaises(ValueError):
            resource_governor.decide([], [1, 2])

    # {"責務":"予算の項目が無い・負・bool の時に ValueError になることを確かめる",
    #  "処理":["項目が無い予算、負の値、bool を判定する"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_budget_bad_values_raise(self):
        missing = {"vram_mb": 1, "ram_mb": 1, "reserve_vram_mb": 0}
        with self.assertRaises(ValueError):
            resource_governor.decide([], missing)
        with self.assertRaises(ValueError):
            resource_governor.decide([], self.budget(ram_mb=-1))
        with self.assertRaises(ValueError):
            resource_governor.decide([], self.budget(vram_mb=True))

    # {"責務":"タスクの型や範囲が不正な時に ValueError になることを確かめる",
    #  "処理":["priority の範囲外、running の型、資源の小数などを判定する"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_task_bad_values_raise(self):
        with self.assertRaises(ValueError):
            resource_governor.decide([self.task("a", priority=10)], self.budget())
        with self.assertRaises(ValueError):
            resource_governor.decide([self.task("a", priority=-1)], self.budget())
        bad_running = self.task("a")
        bad_running["running"] = 1
        with self.assertRaises(ValueError):
            resource_governor.decide([bad_running], self.budget())
        with self.assertRaises(ValueError):
            resource_governor.decide([self.task("a", vram=1.5)], self.budget())

    # {"責務":"タスクが list や辞書でない時、名前が空の時に ValueError になることを確かめる",
    #  "処理":["tasks に辞書を渡す、要素が辞書でない、名前が空を判定する"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_tasks_shape_errors_raise(self):
        with self.assertRaises(ValueError):
            resource_governor.decide({"name": "a"}, self.budget())
        with self.assertRaises(ValueError):
            resource_governor.decide(["x"], self.budget())
        with self.assertRaises(ValueError):
            resource_governor.decide([self.task("")], self.budget())

    # {"責務":"タスクの項目が無い時に ValueError になることを確かめる",
    #  "処理":["running の無いタスクを判定する"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_missing_task_key_raises(self):
        incomplete = {"name": "a", "priority": 1, "vram_mb": 1, "ram_mb": 1}
        with self.assertRaises(ValueError):
            resource_governor.decide([incomplete], self.budget())

    # {"責務":"優先度の境界 0 と 9 が受け付けられることを確かめる",
    #  "処理":["優先度 0 と 9 のタスクを判定する"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_priority_bounds_are_accepted(self):
        tasks = [self.task("p0", priority=0), self.task("p9", priority=9)]
        result = resource_governor.decide(tasks, self.budget())
        self.assertEqual(result["run"], ["p9", "p0"])

    # {"責務":"予算の使用量が上限ちょうどの時に収まることを確かめる",
    #  "処理":["残りと同じ量のタスクを判定する"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_exact_fit_is_admitted(self):
        result = resource_governor.decide([self.task("exact", vram=1000, ram=2000)], self.budget())
        self.assertEqual(result["run"], ["exact"])


if __name__ == "__main__":
    unittest.main()
