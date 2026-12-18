# 判断: 純粋関数。副作用なし。
# 試験: neo_agent_timeout_mode_check の正常系・エラーを確認する
import unittest
from neo_agent_timeout_mode_check import neo_agent_timeout_mode_check


class TestNeoAgentTimeoutModeCheck(unittest.TestCase):
    # short・normal・long はいずれも ok
    def test_allowed_modes_are_ok(self):
        for mode in ("short", "normal", "long"):
            with self.subTest(mode=mode):
                self.assertEqual(neo_agent_timeout_mode_check(mode), {"ok": True, "problems": []})

    # 大文字は許容しない（problems に入る）
    def test_uppercase_reports_problem(self):
        result = neo_agent_timeout_mode_check("SHORT")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 空文字は問題点になる
    def test_empty_reports_problem(self):
        self.assertFalse(neo_agent_timeout_mode_check("")["ok"])

    # str 以外は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_timeout_mode_check(1)


if __name__ == "__main__":
    unittest.main()
