import unittest

from neo_caption_pick import neo_caption_pick


class NeoCaptionPickTest(unittest.TestCase):
    # 正常系: 空でない最初の候補を前後の空白を除いて返す

    def test_returns_first_nonblank_stripped(self):
        self.assertEqual(neo_caption_pick(["  ", "  猫が座る  ", "犬"]), "猫が座る")

    def test_returns_first_when_it_is_valid(self):
        self.assertEqual(neo_caption_pick(["夕焼け"]), "夕焼け")

    # 拒否系: 空リスト・全部空白・型違いを確認する

    def test_rejects_empty_list_and_all_blank(self):
        with self.assertRaises(ValueError):
            neo_caption_pick([])
        with self.assertRaises(ValueError):
            neo_caption_pick(["", "   "])

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_caption_pick("猫")
        with self.assertRaises(TypeError):
            neo_caption_pick(["猫", 1])


if __name__ == "__main__":
    unittest.main()
