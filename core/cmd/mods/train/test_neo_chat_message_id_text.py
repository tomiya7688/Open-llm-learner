import inspect
import json
import unittest

from neo_chat_message_id_text import neo_chat_message_id_text


class NeoChatMessageIdTextTest(unittest.TestCase):
    # 正常系: 6 桁の 0 埋め表示になる

    def test_zero_padded_six_digits(self):
        self.assertEqual(neo_chat_message_id_text(1), "#000001")
        self.assertEqual(neo_chat_message_id_text(42), "#000042")
        self.assertEqual(neo_chat_message_id_text(999999), "#999999")

    # 範囲外: 1 未満と 6 桁を超える値は ValueError

    def test_out_of_range_raises_value_error(self):
        for number in (0, -1, 1000000):
            with self.assertRaises(ValueError):
                neo_chat_message_id_text(number)

    # 型違い: bool を含め TypeError になる

    def test_non_int_raises_type_error(self):
        for value in ("1", 1.0, None, True):
            with self.assertRaises(TypeError):
                neo_chat_message_id_text(value)

    # 仕様コメント: 公開関数の直前の JSON 風コメントが読めること

    def test_json_comment_is_parseable(self):
        module_lines = open(inspect.getsourcefile(neo_chat_message_id_text), encoding="utf-8").read().splitlines()
        index = next(i for i, line in enumerate(module_lines) if line.startswith("def neo_chat_message_id_text("))
        data = json.loads(module_lines[index - 1][1:].strip())
        self.assertIn("責務", data)


if __name__ == "__main__":
    unittest.main()
