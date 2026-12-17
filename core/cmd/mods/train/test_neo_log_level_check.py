import unittest

from neo_log_level_check import neo_log_level_check


class NeoLogLevelCheckTest(unittest.TestCase):
    # 正常系: 許容される 4 語を確認する

    def test_debug_is_ok(self):
        self.assertEqual(neo_log_level_check("debug"), {"ok": True, "problems": []})

    def test_info_is_ok(self):
        self.assertEqual(neo_log_level_check("info"), {"ok": True, "problems": []})

    def test_warn_is_ok(self):
        self.assertEqual(neo_log_level_check("warn"), {"ok": True, "problems": []})

    def test_error_is_ok(self):
        self.assertEqual(neo_log_level_check("error"), {"ok": True, "problems": []})

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_log_level_check("info")["problems"], [])

    def test_ok_flag_is_true_bool(self):
        self.assertIs(neo_log_level_check("warn")["ok"], True)

    def test_result_has_only_ok_and_problems_keys(self):
        self.assertEqual(set(neo_log_level_check("debug").keys()), {"ok", "problems"})

    def test_repeated_calls_are_stable(self):
        self.assertEqual(neo_log_level_check("error"), neo_log_level_check("error"))

    # 拒否系: 未知の語と型違いを確認する

    def test_uppercase_is_unknown(self):
        self.assertEqual(neo_log_level_check("INFO"), {"ok": False, "problems": ["未知のログレベル"]})

    def test_warning_is_unknown(self):
        self.assertEqual(neo_log_level_check("warning"), {"ok": False, "problems": ["未知のログレベル"]})

    def test_trace_is_unknown(self):
        self.assertFalse(neo_log_level_check("trace")["ok"])

    def test_empty_string_is_unknown(self):
        self.assertEqual(neo_log_level_check("")["problems"], ["未知のログレベル"])

    def test_space_padded_is_unknown(self):
        self.assertFalse(neo_log_level_check(" info")["ok"])

    def test_fatal_is_unknown(self):
        self.assertFalse(neo_log_level_check("fatal")["ok"])

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_log_level_check(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_log_level_check(1)


if __name__ == "__main__":
    unittest.main()
