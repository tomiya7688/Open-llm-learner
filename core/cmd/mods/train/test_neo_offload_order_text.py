import unittest

from neo_offload_order_text import offload_order_line


class OffloadOrderLineTest(unittest.TestCase):
    # 正常系: 番号付きの連結と空リストの文言を確認する

    def test_joins_numbered_layers(self):
        self.assertEqual(offload_order_line(["層A", "層B"]), "1. 層A → 2. 層B")

    def test_empty_list_returns_no_order_text(self):
        self.assertEqual(offload_order_line([]), "退避の順番なし")

    # 拒否系: 不正な要素と型違いを確認する

    def test_rejects_empty_string_element(self):
        with self.assertRaises(ValueError):
            offload_order_line(["層A", ""])

    def test_rejects_non_list(self):
        with self.assertRaises(TypeError):
            offload_order_line("層A")


if __name__ == "__main__":
    unittest.main()
