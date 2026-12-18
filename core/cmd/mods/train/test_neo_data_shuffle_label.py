import unittest

from neo_data_shuffle_label import neo_data_shuffle_label


class NeoDataShuffleLabelTest(unittest.TestCase):
    # 正常系: True は「並べ替える」、False は「並べ替えない」
    def test_labels(self):
        self.assertEqual(neo_data_shuffle_label(True), "並べ替える")
        self.assertEqual(neo_data_shuffle_label(False), "並べ替えない")

    # 型エラー: int の 1 や 0、None、str は TypeError（bool として扱わない）
    def test_type_error(self):
        for bad in [1, 0, None, "True"]:
            with self.assertRaises(TypeError):
                neo_data_shuffle_label(bad)


if __name__ == "__main__":
    unittest.main()
