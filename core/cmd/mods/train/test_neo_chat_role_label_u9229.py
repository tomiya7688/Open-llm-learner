import inspect
import json
import unittest

from neo_chat_role_label_u9229 import neo_chat_role_label_u9229


class NeoChatRoleLabelU9229Test(unittest.TestCase):
    # 正常系: 3 つの発言者の表示名を確認する

    def test_user_assistant_system_labels(self):
        self.assertEqual(neo_chat_role_label_u9229("user"), "あなた")
        self.assertEqual(neo_chat_role_label_u9229("assistant"), "アシスタント")
        self.assertEqual(neo_chat_role_label_u9229("system"), "システム")

    # 拒否系: 対応表に無い値は ValueError

    def test_unknown_role_raises_value_error(self):
        for role in ("tool", "User", ""):
            with self.assertRaises(ValueError):
                neo_chat_role_label_u9229(role)

    # 型違い: str 以外は TypeError

    def test_non_str_raises_type_error(self):
        for value in (None, 0, True):
            with self.assertRaises(TypeError):
                neo_chat_role_label_u9229(value)

    # 仕様コメント: 公開関数の直前の JSON 風コメントが読めること

    def test_json_comment_is_parseable(self):
        module_lines = open(inspect.getsourcefile(neo_chat_role_label_u9229), encoding="utf-8").read().splitlines()
        index = next(i for i, line in enumerate(module_lines) if line.startswith("def neo_chat_role_label_u9229("))
        data = json.loads(module_lines[index - 1][1:].strip())
        self.assertIn("責務", data)


if __name__ == "__main__":
    unittest.main()
