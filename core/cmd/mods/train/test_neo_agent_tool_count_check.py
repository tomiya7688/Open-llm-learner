# neo_agent_tool_count_check（U9191）の試験。標準ライブラリの unittest だけを使う。
# {"責務": "道具の数の上限検査の正常系・境界・型エラーを試験する"}
import unittest

from neo_agent_tool_count_check import neo_agent_tool_count_check


class NeoAgentToolCountCheckTest(unittest.TestCase):
    # {"責務": {"NeoAgentToolCountCheckTest": "道具の数の検査結果と拒否する入力を試験する"}}

    # 試験名: 上限以下なら ok になる
    def test_within_limit_is_ok(self):
        # 数が上限より少ない場合と等しい場合は ok
        self.assertEqual(neo_agent_tool_count_check(3, 5), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_tool_count_check(5, 5), {"ok": True, "problems": []})

    # 試験名: 上限を超えると問題を一つ返す
    def test_over_limit_reports_problem(self):
        # 境界の一つ上で「道具が多すぎる」が入る
        result = neo_agent_tool_count_check(6, 5)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["道具が多すぎる"])

    # 試験名: 数 0 は境界として受け付ける
    def test_zero_tools_is_ok(self):
        # 道具が無い場合も ok
        self.assertTrue(neo_agent_tool_count_check(0, 1)["ok"])

    # 試験名: 上限 0 以下は ValueError
    def test_invalid_range_raises_value_error(self):
        # 数が負、上限が 0 の場合は ValueError
        with self.assertRaises(ValueError):
            neo_agent_tool_count_check(-1, 5)
        with self.assertRaises(ValueError):
            neo_agent_tool_count_check(1, 0)

    # 試験名: 型が違う・bool は TypeError
    def test_wrong_type_raises_type_error(self):
        # str や float、bool は TypeError
        with self.assertRaises(TypeError):
            neo_agent_tool_count_check("3", 5)
        with self.assertRaises(TypeError):
            neo_agent_tool_count_check(3, 5.0)
        with self.assertRaises(TypeError):
            neo_agent_tool_count_check(True, 5)


if __name__ == "__main__":
    unittest.main()
