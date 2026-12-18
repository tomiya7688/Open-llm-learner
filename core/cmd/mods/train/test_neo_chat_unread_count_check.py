import inspect
import json
import unittest

from neo_chat_unread_count_check import neo_chat_unread_count_check


class NeoChatUnreadCountCheckTest(unittest.TestCase):
    # 正常系: 範囲の両端と中央は ok になる

    def test_in_range_is_ok(self):
        for count in (0, 1, 500, 999):
            self.assertEqual(neo_chat_unread_count_check(count), {"ok": True, "problems": []})

    # 範囲外: problems に理由が入る

    def test_out_of_range_reports_problem(self):
        for count in (-1, 1000):
            result = neo_chat_unread_count_check(count)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 型違い: bool を含め TypeError になる

    def test_non_int_raises_type_error(self):
        for value in ("1", 1.0, None, True):
            with self.assertRaises(TypeError):
                neo_chat_unread_count_check(value)

    # 仕様コメント: 公開関数の直前の JSON 風コメントが読めること

    def test_json_comment_is_parseable(self):
        module_lines = open(inspect.getsourcefile(neo_chat_unread_count_check), encoding="utf-8").read().splitlines()
        index = next(i for i, line in enumerate(module_lines) if line.startswith("def neo_chat_unread_count_check("))
        data = json.loads(module_lines[index - 1][1:].strip())
        self.assertIn("責務", data)


if __name__ == "__main__":
    unittest.main()
