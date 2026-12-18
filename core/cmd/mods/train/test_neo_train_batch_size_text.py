import unittest

from neo_train_batch_size_text import neo_train_batch_size_text


class NeoTrainBatchSizeTextTest(unittest.TestCase):
    # 正常系: 範囲内の整数を「バッチ N」にする

    def test_formats_in_range(self):
        self.assertEqual(neo_train_batch_size_text(1), "バッチ 1")
        self.assertEqual(neo_train_batch_size_text(4096), "バッチ 4096")

    # 範囲外は ValueError

    def test_rejects_out_of_range(self):
        for value in (0, 4097):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    neo_train_batch_size_text(value)

    # 拒否系: bool と文字列は TypeError

    def test_rejects_bool_and_string(self):
        for value in (True, "8"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_train_batch_size_text(value)


if __name__ == "__main__":
    unittest.main()
