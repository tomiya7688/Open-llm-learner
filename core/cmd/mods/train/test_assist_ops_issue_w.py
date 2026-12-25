# Issue #155 の補助操作（assist_ops_issue_w）の試験。op の登録と、要求の検査・結果の形を確かめる。

import unittest

import assist_ops_issue_w
from assist_ops_issue_w import OPS, run_reuse_missing, run_reuse_plan


# {"責務":"試験用の容量ユニットを作る","処理":["id・能力名・使用回数を dict にまとめる"],"引数":{"uid":"ユニットの id","ability":"能力名","used":"使用回数"},"戻り値":"容量ユニットの dict","副作用":"なし","エラー":"なし"}
def u(uid, ability, used):
    return {"id": uid, "ability": ability, "used": used}


class OpsRegistryTest(unittest.TestCase):
    # op の登録名が、仕様どおり 2 つだけあることを確かめる
    def test_ops_keys(self):
        self.assertEqual(set(OPS), {"utility_reuse_plan", "utility_reuse_missing"})

    # 登録の関数が、それぞれの処理関数を指すことを確かめる
    def test_ops_point_to_handlers(self):
        self.assertIs(OPS["utility_reuse_plan"], run_reuse_plan)
        self.assertIs(OPS["utility_reuse_missing"], run_reuse_missing)


class RunReusePlanTest(unittest.TestCase):
    # 計画の結果が plan の項目に入って返ることを確かめる
    def test_returns_plan(self):
        params = {"units": [u("a1", "A", 3), u("a2", "A", 1)], "need": {"A": 1}}
        result = run_reuse_plan(params)
        self.assertEqual(set(result), {"plan"})
        self.assertEqual(result["plan"]["keep"], ["a1"])
        self.assertEqual(result["plan"]["reuse"], ["a2"])

    # keep_min を指定すると、その値で保持数が決まることを確かめる
    def test_keep_min_param_used(self):
        params = {"units": [u("a1", "A", 3), u("a2", "A", 2)], "need": {}, "keep_min": 2}
        result = run_reuse_plan(params)
        self.assertEqual(result["plan"]["keep"], ["a1", "a2"])

    # keep_min を省くと 1 として扱われることを確かめる
    def test_keep_min_defaults_to_one(self):
        params = {"units": [u("a1", "A", 3), u("a2", "A", 2)], "need": {}}
        result = run_reuse_plan(params)
        self.assertEqual(result["plan"]["keep"], ["a1"])

    # 要求が dict でない時は、TypeError になることを確かめる
    def test_params_not_dict_is_type_error(self):
        with self.assertRaises(TypeError):
            run_reuse_plan([("units", [])])

    # units の項目が無い時は、日本語の ValueError になることを確かめる
    def test_missing_units_is_value_error(self):
        with self.assertRaises(ValueError) as cm:
            run_reuse_plan({"need": {}})
        self.assertIn("units", str(cm.exception))


class RunReuseMissingTest(unittest.TestCase):
    # 不足数が missing の項目に入って返ることを確かめる
    def test_returns_missing(self):
        params = {"units": [u("a1", "A", 3), u("a2", "A", 2), u("a3", "A", 1)],
                  "need": {"A": 1, "B": 2}}
        result = run_reuse_missing(params)
        self.assertEqual(result, {"missing": {"A": 0, "B": 0}})

    # 再利用ユニットが足りない時は、残りの不足数が返ることを確かめる
    def test_partial_missing(self):
        params = {"units": [u("a1", "A", 3), u("a2", "A", 2)], "need": {"B": 4}}
        result = run_reuse_missing(params)
        self.assertEqual(result["missing"], {"B": 3})

    # 要求が dict でない時は、TypeError になることを確かめる
    def test_params_not_dict_is_type_error(self):
        with self.assertRaises(TypeError):
            run_reuse_missing(None)

    # need の項目が無い時は、日本語の ValueError になることを確かめる
    def test_missing_need_is_value_error(self):
        with self.assertRaises(ValueError) as cm:
            run_reuse_missing({"units": []})
        self.assertIn("need", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
