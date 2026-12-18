import unittest

from neo_chunk_count_text import neo_chunk_count_text


class NeoChunkCountTextTest(unittest.TestCase):
    # 正常系: 重なりなしと重なりありの片数を確認する

    def test_without_overlap(self):
        self.assertEqual(neo_chunk_count_text(10, 4, 0), "3 片")
        self.assertEqual(neo_chunk_count_text(8, 4, 0), "2 片")

    def test_with_overlap(self):
        self.assertEqual(neo_chunk_count_text(10, 4, 2), "4 片")
        self.assertEqual(neo_chunk_count_text(5, 4, 3), "2 片")

    def test_short_text_and_zero_length(self):
        self.assertEqual(neo_chunk_count_text(3, 4, 0), "1 片")
        self.assertEqual(neo_chunk_count_text(0, 4, 0), "0 片")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_chunk_count_text(-1, 4, 0)
        with self.assertRaises(ValueError):
            neo_chunk_count_text(10, 0, 0)
        with self.assertRaises(ValueError):
            neo_chunk_count_text(10, 4, -1)
        with self.assertRaises(ValueError):
            neo_chunk_count_text(10, 4, 4)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_chunk_count_text(True, 4, 0)
        with self.assertRaises(TypeError):
            neo_chunk_count_text(10, 4.0, 0)


if __name__ == "__main__":
    unittest.main()
