import unittest

from neo_dataset_split_text import neo_dataset_split_text


class NeoDatasetSplitTextTest(unittest.TestCase):
    # 正常系: 割合を百分率の整数にした表示を確認する

    def test_formats_percentages(self):
        self.assertEqual(
            neo_dataset_split_text(0.8, 0.1, 0.1),
            "学習 80% / 検証 10% / 試験 10%",
        )

    def test_rounds_half_up(self):
        # 0.125 は 12.5 になり、切り上げで 13 になる
        self.assertEqual(
            neo_dataset_split_text(0.125, 0.375, 0.5),
            "学習 13% / 検証 38% / 試験 50%",
        )

    def test_accepts_tiny_sum_error(self):
        self.assertEqual(
            neo_dataset_split_text(0.7, 0.2, 0.1 + 1e-7),
            "学習 70% / 検証 20% / 試験 10%",
        )

    # 拒否系: 合計違い・範囲外・型違いを確認する

    def test_rejects_wrong_sum(self):
        with self.assertRaises(ValueError):
            neo_dataset_split_text(0.5, 0.2, 0.2)

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_dataset_split_text(-0.1, 0.6, 0.5)
        with self.assertRaises(ValueError):
            neo_dataset_split_text(float("nan"), 0.5, 0.5)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_dataset_split_text(True, 0.0, 0.0)
        with self.assertRaises(TypeError):
            neo_dataset_split_text("0.8", 0.1, 0.1)


if __name__ == "__main__":
    unittest.main()
