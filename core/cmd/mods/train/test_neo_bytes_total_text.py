# neo_bytes_total_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"合計の表記・空リスト・不正な要素と型違いの拒否を試験する"}}
import unittest

from neo_bytes_total_text import total_bytes_text


class TotalBytesTextTest(unittest.TestCase):
    # {"責務":{"TotalBytesTextTest":"total_bytes_text の合計表記と拒否する入力を試験する"}}

    # 試験名: 要素の合計を 1000 進の単位で表す
    def test_sums_and_formats_total(self):
        self.assertEqual(total_bytes_text([1000000000, 500000000]), "1.5GB")
        self.assertEqual(total_bytes_text([1200, 300]), "1.5KB")
        self.assertEqual(total_bytes_text([100, 200, 300]), "600B")

    # 試験名: 空リストは 0B になる
    def test_empty_list_is_zero_bytes(self):
        self.assertEqual(total_bytes_text([]), "0B")

    # 試験名: 負の値と int 以外の要素は ValueError になる
    def test_invalid_element_is_rejected(self):
        with self.assertRaises(ValueError):
            total_bytes_text([10, -1])
        with self.assertRaises(ValueError):
            total_bytes_text([10, "20"])
        with self.assertRaises(ValueError):
            total_bytes_text([True])

    # 試験名: list 以外は TypeError になる
    def test_non_list_is_rejected(self):
        with self.assertRaises(TypeError):
            total_bytes_text((1, 2))
        with self.assertRaises(TypeError):
            total_bytes_text(None)


if __name__ == "__main__":
    unittest.main()
