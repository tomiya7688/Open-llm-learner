# neo_agent_step_limit_check_u9193（U9193）の試験。標準ライブラリの unittest だけを使う。
# {"責務": "手数の上限検査の正常系・境界・型エラーを試験する"}
import unittest

from neo_agent_step_limit_check_u9193 import neo_agent_step_limit_check_u9193


class NeoAgentStepLimitCheckTest(unittest.TestCase):
    # {"責務": {"NeoAgentStepLimitCheckTest": "手数の上限検査の結果と拒否する入力を試験する"}}

    # 試験名: 上限未満なら ok
    def test_below_limit_is_ok(self):
        # 手数 0 と上限より一つ少ない場合は ok
        self.assertEqual(neo_agent_step_limit_check_u9193(0, 3), {"ok": True, "problems": []})
        self.assertTrue(neo_agent_step_limit_check_u9193(2, 3)["ok"])

    # 試験名: 上限に達すると問題を返す
    def test_at_limit_reports_problem(self):
        # 手数が上限と等しい場合は「手数の上限に達した」
        result = neo_agent_step_limit_check_u9193(3, 3)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["手数の上限に達した"])

    # 試験名: 上限を超えても同じ問題を返す
    def test_over_limit_reports_problem(self):
        # 上限を超えた場合も ok にはならない
        self.assertFalse(neo_agent_step_limit_check_u9193(4, 3)["ok"])

    # 試験名: 上限 0 や手数が負は ValueError
    def test_invalid_range_raises_value_error(self):
        # 上限が 0、手数が負の場合は ValueError
        with self.assertRaises(ValueError):
            neo_agent_step_limit_check_u9193(0, 0)
        with self.assertRaises(ValueError):
            neo_agent_step_limit_check_u9193(-1, 3)

    # 試験名: 型が違う・bool は TypeError
    def test_wrong_type_raises_type_error(self):
        # float、str、bool は TypeError
        with self.assertRaises(TypeError):
            neo_agent_step_limit_check_u9193(1.0, 3)
        with self.assertRaises(TypeError):
            neo_agent_step_limit_check_u9193(1, "3")
        with self.assertRaises(TypeError):
            neo_agent_step_limit_check_u9193(False, 3)


if __name__ == "__main__":
    unittest.main()
