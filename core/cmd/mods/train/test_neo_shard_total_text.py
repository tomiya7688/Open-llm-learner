import unittest

from neo_shard_total_text import shard_total_text


class ShardTotalTextTest(unittest.TestCase):
    # 正常系: 単位の選択と小数第2位の表示を確認する

    def test_bytes_below_1024(self):
        self.assertEqual(shard_total_text([0]), "0 B")
        self.assertEqual(shard_total_text([512]), "512 B")
        self.assertEqual(shard_total_text([1023]), "1023 B")

    def test_kilobytes(self):
        self.assertEqual(shard_total_text([1024]), "1.00 KB")
        self.assertEqual(shard_total_text([1536]), "1.50 KB")

    def test_gigabytes_single_element(self):
        self.assertEqual(shard_total_text([1342177280]), "1.25 GB")

    def test_gigabytes_sum_of_parts(self):
        self.assertEqual(shard_total_text([1073741824, 268435456]), "1.25 GB")

    def test_terabytes(self):
        self.assertEqual(shard_total_text([1024 ** 4]), "1.00 TB")

    def test_rounding_promotes_unit(self):
        # 1023.999 KB は小数第2位で 1024.00 になるため MB に上げる
        self.assertEqual(shard_total_text([1048575]), "1.00 MB")

    def test_many_parts_are_summed(self):
        self.assertEqual(shard_total_text([100, 200, 300]), "600 B")

    def test_zero_parts_mixed_with_large(self):
        self.assertEqual(shard_total_text([0, 2048, 0]), "2.00 KB")

    # 異常系: 空・負・型違いを確認する

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            shard_total_text([])

    def test_negative_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            shard_total_text([-1])

    def test_negative_among_positives_raises_value_error(self):
        with self.assertRaises(ValueError):
            shard_total_text([10, -5])

    def test_float_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            shard_total_text([1.5])

    def test_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            shard_total_text(["10"])

    def test_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            shard_total_text([True])

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            shard_total_text(None)

    def test_tuple_raises_type_error(self):
        with self.assertRaises(TypeError):
            shard_total_text((10,))


if __name__ == "__main__":
    unittest.main()
