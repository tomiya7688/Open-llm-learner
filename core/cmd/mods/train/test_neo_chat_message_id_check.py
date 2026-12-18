import inspect
import json
import unittest

from neo_chat_message_id_check import neo_chat_message_id_check


class NeoChatMessageIdCheckTest(unittest.TestCase):
    # 正常系: 1 と 999999 の両端は ok になる

    def test_in_range_is_ok(self):
        for number in (1, 500, 999999):
            self.assertEqual(neo_chat_message_id_check(number), {"ok": True, "problems": []})

    # 範囲外: problems に理由が入る

    def test_out_of_range_reports_problem(self):
        for number in (0, -5, 1000000):
            result = neo_chat_message_id_check(number)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 型違い: bool を含め TypeError になる

    def test_non_int_raises_type_error(self):
        for value in ("1", 1.0, None, False):
            with self.assertRaises(TypeError):
                neo_chat_message_id_check(value)

    # 仕様コメント: 公開関数の直前の JSON 風コメントが読めること

    def test_json_comment_is_parseable(self):
        module_lines = open(inspect.getsourcefile(neo_chat_message_id_check), encoding="utf-8").read().splitlines()
        index = next(i for i, line in enumerate(module_lines) if line.startswith("def neo_chat_message_id_check("))
        data = json.loads(module_lines[index - 1][1:].strip())
        self.assertIn("責務", data)


if __name__ == "__main__":
    unittest.main()
