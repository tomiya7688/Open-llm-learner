"""neo_resume_text の試験。外部接続・ファイル書き込みは行わない。"""

import unittest

from neo_resume_text import resume_line


class ResumeLineNormalTest(unittest.TestCase):
    """正常系の試験。"""

    def test_resume_decision_becomes_resume_line(self):
        # resume の判断は「再開します」の文言になる
        result = resume_line({"action": "resume", "reason": "前回の途中から"})
        self.assertEqual(result, "再開します: 前回の途中から")

    def test_fresh_decision_becomes_fresh_line(self):
        # fresh の判断は「最初から始めます」の文言になる
        result = resume_line({"action": "fresh", "reason": "設定が変わったため"})
        self.assertEqual(result, "最初から始めます: 設定が変わったため")


class ResumeLineRejectTest(unittest.TestCase):
    """拒否系の試験。"""

    def test_unknown_action_raises_value_error(self):
        # resume と fresh 以外の action は ValueError
        with self.assertRaises(ValueError):
            resume_line({"action": "stop", "reason": "理由"})

    def test_missing_key_raises_value_error(self):
        # action か reason が無ければ ValueError
        with self.assertRaises(ValueError):
            resume_line({"action": "resume"})

    def test_empty_reason_raises_value_error(self):
        # 空白だけの reason は ValueError
        with self.assertRaises(ValueError):
            resume_line({"action": "fresh", "reason": "   "})

    def test_non_dict_raises_type_error(self):
        # dict 以外の入力は TypeError
        with self.assertRaises(TypeError):
            resume_line(["resume", "理由"])

    def test_non_str_reason_raises_type_error(self):
        # reason が str 以外なら TypeError
        with self.assertRaises(TypeError):
            resume_line({"action": "resume", "reason": 123})


if __name__ == "__main__":
    unittest.main()
