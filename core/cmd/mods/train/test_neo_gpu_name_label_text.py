import unittest

from neo_gpu_name_label_text import gpu_name_label


class GpuNameLabelTest(unittest.TestCase):
    # 正常系: GPU 名が「GPU: 名前」の形になることを確認する

    def test_shows_gpu_name(self):
        self.assertEqual(gpu_name_label("RTX 4090"), "GPU: RTX 4090")

    # 範囲境界: 前後の空白の除去と空の扱いを確認する

    def test_strips_surrounding_spaces(self):
        self.assertEqual(gpu_name_label("  A100  "), "GPU: A100")

    def test_empty_or_blank_means_no_gpu(self):
        self.assertEqual(gpu_name_label(""), "GPU なし")
        self.assertEqual(gpu_name_label("   "), "GPU なし")

    # 拒否系: 型違い（bool を含む）を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            gpu_name_label(None)
        with self.assertRaises(TypeError):
            gpu_name_label(True)
        with self.assertRaises(TypeError):
            gpu_name_label(1)


if __name__ == "__main__":
    unittest.main()
