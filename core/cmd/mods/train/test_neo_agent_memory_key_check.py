import unittest

from neo_agent_memory_key_check import neo_agent_memory_key_check


class NeoAgentMemoryKeyCheckTest(unittest.TestCase):
    # 正常系: 英小文字・数字・アンダースコアの 1〜64 字は ok になることを確認する

    def test_ok_for_valid_keys(self):
        self.assertEqual(neo_agent_memory_key_check("a"), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_memory_key_check("user_name_01"), {"ok": True, "problems": []})

    # 境界: 64 字は ok、65 字は問題になることを確認する

    def test_length_boundary(self):
        self.assertTrue(neo_agent_memory_key_check("a" * 64)["ok"])
        self.assertEqual(
            neo_agent_memory_key_check("a" * 65),
            {"ok": False, "problems": ["記憶の鍵が不正"]},
        )

    # 拒否系: 空・大文字・記号・末尾の改行は問題として返す

    def test_problem_for_invalid_characters(self):
        for key in ["", "Key", "a-b", "かな", "a\n", "a b"]:
            with self.subTest(key=key):
                self.assertEqual(
                    neo_agent_memory_key_check(key),
                    {"ok": False, "problems": ["記憶の鍵が不正"]},
                )

    # 型エラー: str 以外は TypeError にする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_memory_key_check(1)
        with self.assertRaises(TypeError):
            neo_agent_memory_key_check(None)


if __name__ == "__main__":
    unittest.main()
