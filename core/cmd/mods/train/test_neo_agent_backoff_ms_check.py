# neo_agent_backoff_ms_check（U9255）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_agent_backoff_ms_check import neo_agent_backoff_ms_check


class NeoAgentBackoffMsCheckTest(unittest.TestCase):
    # 0 から 60000 までは ok、範囲外は problems に入ることを試験する

    # 試験名: 境界の 0 と 60000 は ok
    def test_bounds_are_ok(self):
        self.assertEqual(neo_agent_backoff_ms_check(0), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_backoff_ms_check(60000), {"ok": True, "problems": []})

    # 試験名: 範囲の外は ok が false で problems に 1 件入る
    def test_out_of_range_adds_problem(self):
        for ms in (60001, -1):
            with self.subTest(ms=ms):
                result = neo_agent_backoff_ms_check(ms)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 試験名: 文字列と bool は TypeError
    def test_string_and_bool_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_backoff_ms_check("100")
        with self.assertRaises(TypeError):
            neo_agent_backoff_ms_check(True)


if __name__ == "__main__":
    unittest.main()
