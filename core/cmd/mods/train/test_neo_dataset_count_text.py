# neo_dataset_count_text の試験。正常系と拒否系を unittest で確かめる。
import unittest

from neo_dataset_count_text import dataset_count_line


class DatasetCountLineTest(unittest.TestCase):
    # 正常系: 3 桁区切りの表示と 0 件の表示

    def test_groups_thousands(self):
        # 1234 件は『データ 1,234 件』
        self.assertEqual(dataset_count_line(1234), "データ 1,234 件")

    def test_zero_is_shown(self):
        # 0 件も『データ 0 件』と表示する
        self.assertEqual(dataset_count_line(0), "データ 0 件")

    # 拒否系: 負の件数と型違い（bool を含む）を拒否すること

    def test_rejects_negative(self):
        # 負の件数は ValueError
        with self.assertRaises(ValueError):
            dataset_count_line(-5)

    def test_rejects_bool(self):
        # bool は件数として扱わず TypeError
        with self.assertRaises(TypeError):
            dataset_count_line(False)

    def test_rejects_float(self):
        # 小数は int でないので TypeError
        with self.assertRaises(TypeError):
            dataset_count_line(1.5)


if __name__ == "__main__":
    unittest.main()
