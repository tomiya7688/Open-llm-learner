import unittest

from neo_stop_word_check import neo_stop_word_check


class NeoStopWordCheckTest(unittest.TestCase):
    # 正常系: 空でなく 64 文字以下なら ok になることを確認する

    def test_accepts_short_non_empty_string(self):
        self.assertEqual(neo_stop_word_check("\n"), {"ok": True, "problems": []})

    def test_accepts_exactly_64_characters(self):
        self.assertEqual(neo_stop_word_check("a" * 64), {"ok": True, "problems": []})

    # 拒否系: 空または 65 文字以上は problems に載ることを確認する

    def test_rejects_empty_string(self):
        self.assertEqual(
            neo_stop_word_check(""),
            {"ok": False, "problems": ["停止文字列が不正"]},
        )

    def test_rejects_over_64_characters(self):
        self.assertEqual(
            neo_stop_word_check("a" * 65),
            {"ok": False, "problems": ["停止文字列が不正"]},
        )

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_stop_word_check(None)
        with self.assertRaises(TypeError):
            neo_stop_word_check(1)


if __name__ == "__main__":
    unittest.main()
