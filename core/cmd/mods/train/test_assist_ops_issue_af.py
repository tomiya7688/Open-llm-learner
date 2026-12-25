# assist_ops_issue_af の op（utility_resource_decide）の試験。標準ライブラリの unittest のみを使う。
import unittest

import assist_ops_issue_af


# {"責務":"資源判定の op の入口を確かめる試験の集まり",
#  "処理":["op の登録を確かめる","正常な要求の結果を確かめる","型と項目の検査を確かめる"],
#  "引数":{},
#  "戻り値":"なし（unittest が結果を表示する）",
#  "副作用":"なし",
#  "エラー":"試験が失敗した時は unittest が報告する"}
class AssistOpsIssueAfTest(unittest.TestCase):

    # {"責務":"試験用の正常な要求の辞書を作る",
    #  "処理":["タスクと予算を入れた辞書を返す"],
    #  "引数":{},
    #  "戻り値":"要求の辞書",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def request(self):
        return {
            "tasks": [
                {"name": "a", "priority": 9, "vram_mb": 600, "ram_mb": 100, "running": False},
                {"name": "b", "priority": 1, "vram_mb": 600, "ram_mb": 100, "running": True},
            ],
            "budget": {"vram_mb": 1000, "ram_mb": 2000, "reserve_vram_mb": 0, "reserve_ram_mb": 0},
        }

    # {"責務":"op の対応表に utility_resource_decide が入っていることを確かめる",
    #  "処理":["OPS のキーと値を確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_ops_registers_resource_decide(self):
        self.assertIs(assist_ops_issue_af.OPS["utility_resource_decide"], assist_ops_issue_af.run_resource_decide)

    # {"責務":"正常な要求で decision が返ることを確かめる",
    #  "処理":["要求を op に渡す","run と pause の結果を確かめる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_normal_request_returns_decision(self):
        out = assist_ops_issue_af.run_resource_decide(self.request())
        self.assertEqual(out["decision"]["run"], ["a"])
        self.assertEqual(out["decision"]["pause"], ["b"])
        self.assertEqual(out["decision"]["reason"]["b"], "優先度が低く退避")

    # {"責務":"params が辞書でない時に TypeError になることを確かめる",
    #  "処理":["list と None を渡す"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_params_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_af.run_resource_decide([1, 2])
        with self.assertRaises(TypeError):
            assist_ops_issue_af.run_resource_decide(None)

    # {"責務":"tasks や budget が無い時に ValueError になることを確かめる",
    #  "処理":["tasks の無い要求と budget の無い要求を渡す"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_missing_keys_raise_value_error(self):
        no_tasks = {"budget": self.request()["budget"]}
        with self.assertRaises(ValueError):
            assist_ops_issue_af.run_resource_decide(no_tasks)
        no_budget = {"tasks": self.request()["tasks"]}
        with self.assertRaises(ValueError):
            assist_ops_issue_af.run_resource_decide(no_budget)

    # {"責務":"値が不正な時に decide の ValueError がそのまま伝わることを確かめる",
    #  "処理":["名前が重複する要求を渡す"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_invalid_values_raise_value_error(self):
        req = self.request()
        req["tasks"].append(dict(req["tasks"][0]))
        with self.assertRaises(ValueError):
            assist_ops_issue_af.run_resource_decide(req)

    # {"責務":"予算が不正な時に ValueError になることを確かめる",
    #  "処理":["予算の値に負の数を入れた要求を渡す"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_negative_budget_raises_value_error(self):
        req = self.request()
        req["budget"]["vram_mb"] = -5
        with self.assertRaises(ValueError):
            assist_ops_issue_af.run_resource_decide(req)

    # {"責務":"要求の辞書が書き換えられないことを確かめる",
    #  "処理":["判定の前後で要求を比べる"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def test_request_is_not_mutated(self):
        req = self.request()
        before = repr(req)
        assist_ops_issue_af.run_resource_decide(req)
        self.assertEqual(repr(req), before)


if __name__ == "__main__":
    unittest.main()
