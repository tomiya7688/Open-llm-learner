import unittest

from neo_chat_folder_name_check import neo_chat_folder_name_check


class NeoChatFolderNameCheckTest(unittest.TestCase):
    # 空でなく 64 文字以下なら ok になること
    def test_valid_ok(self):
        self.assertEqual(neo_chat_folder_name_check("仕事"), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_folder_name_check("a" * 64), {"ok": True, "problems": []})

    # 空なら problems に入ること
    def test_empty_has_problem(self):
        result = neo_chat_folder_name_check("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 65 文字以上なら problems に入ること
    def test_too_long_has_problem(self):
        result = neo_chat_folder_name_check("a" * 65)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # str 以外は TypeError になること
    def test_type_error(self):
        for bad in (None, 1, b"abc", ["a"]):
            with self.assertRaises(TypeError):
                neo_chat_folder_name_check(bad)


if __name__ == "__main__":
    unittest.main()
