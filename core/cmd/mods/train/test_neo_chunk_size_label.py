import unittest

from neo_chunk_size_label import neo_chunk_size_label


class NeoChunkSizeLabelTest(unittest.TestCase):
    # 正常系: 文字数の表示を確認する

    def test_shows_size(self):
        self.assertEqual(neo_chunk_size_label(500), "1 件あたり 500 文字")
        self.assertEqual(neo_chunk_size_label(1), "1 件あたり 1 文字")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_below_one(self):
        with self.assertRaises(ValueError):
            neo_chunk_size_label(0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_chunk_size_label(True)
        with self.assertRaises(TypeError):
            neo_chunk_size_label(10.0)


if __name__ == "__main__":
    unittest.main()
