# neo_agent_timeout_check（U9195）の試験。標準ライブラリの unittest だけを使う。
# {"責務": "道具の実行時間の検査の正常系・境界・型エラーを試験する"}
import unittest

from neo_agent_timeout_check import neo_agent_timeout_check


class NeoAgentTimeoutCheckTest(unittest.TestCase):
    # {"責務": {"NeoAgentTimeoutCheckTest": "実行時間の検査結果と拒否する入力を試験する"}}

    # 試験名: 上限以下なら ok
    def test_within_limit_is_ok(self):
        # 実行秒が上限より小さい場合と等しい場合は ok
        self.assertEqual(neo_agent_timeout_check(1.5, 2.0), {"ok": True, "problems": []})
        self.assertTrue(neo_agent_timeout_check(2.0, 2.0)["ok"])

    # 試験名: 上限を超えると問題を返す
    def test_over_limit_reports_problem(self):
        # 上限を少しでも超えると「実行時間が長すぎる」
        result = neo_agent_timeout_check(2.0001, 2.0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["実行時間が長すぎる"])

    # 試験名: 0 以下は ValueError
    def test_non_positive_raises_value_error(self):
        # 実行秒が 0、上限が負の場合は ValueError
        with self.assertRaises(ValueError):
            neo_agent_timeout_check(0.0, 2.0)
        with self.assertRaises(ValueError):
            neo_agent_timeout_check(1.0, -1.0)

    # 試験名: int・str・bool は TypeError
    def test_wrong_type_raises_type_error(self):
        # int は float ではないので TypeError、str と bool も TypeError
        with self.assertRaises(TypeError):
            neo_agent_timeout_check(1, 2.0)
        with self.assertRaises(TypeError):
            neo_agent_timeout_check("1.0", 2.0)
        with self.assertRaises(TypeError):
            neo_agent_timeout_check(1.0, True)


if __name__ == "__main__":
    unittest.main()
