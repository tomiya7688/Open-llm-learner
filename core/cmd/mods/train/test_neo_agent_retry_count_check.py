# neo_agent_retry_count_check（U9254）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_agent_retry_count_check import neo_agent_retry_count_check


class NeoAgentRetryCountCheckTest(unittest.TestCase):
    # 0 から 5 までは ok、範囲外は problems に入ることを試験する

    # 試験名: 境界の 0 と 5 は ok
    def test_bounds_are_ok(self):
        self.assertEqual(neo_agent_retry_count_check(0), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_retry_count_check(5), {"ok": True, "problems": []})

    # 試験名: 6 と -1 は ok が false で problems に 1 件入る
    def test_out_of_range_adds_problem(self):
        for count in (6, -1):
            with self.subTest(count=count):
                result = neo_agent_retry_count_check(count)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 試験名: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_retry_count_check(False)


if __name__ == "__main__":
    unittest.main()
