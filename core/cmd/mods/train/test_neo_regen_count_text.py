import unittest

from neo_regen_count_text import neo_regen_count_text


class NeoRegenCountTextTest(unittest.TestCase):
    # 正常系: 初回と再生成の表示を確認する

    def test_zero_is_first_response(self):
        self.assertEqual(neo_regen_count_text(0), "初回の応答")

    def test_one_or_more_is_regen_count(self):
        self.assertEqual(neo_regen_count_text(1), "再生成 1 回目")
        self.assertEqual(neo_regen_count_text(3), "再生成 3 回目")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_regen_count_text(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_regen_count_text(False)
        with self.assertRaises(TypeError):
            neo_regen_count_text("1")


if __name__ == "__main__":
    unittest.main()
