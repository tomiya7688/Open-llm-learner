import unittest

from neo_lr_candidates_text import neo_lr_candidates_text


class NeoLrCandidatesTextTest(unittest.TestCase):
    # 正常系: 件数と最小・最大を指数表記で表示することを確認する

    def test_shows_count_min_and_max(self):
        self.assertEqual(
            neo_lr_candidates_text([1e-4, 3e-5, 2e-3]),
            "候補 3 件（最小 3.00e-05、最大 2.00e-03）",
        )

    def test_accepts_single_value(self):
        self.assertEqual(
            neo_lr_candidates_text([0.001]),
            "候補 1 件（最小 1.00e-03、最大 1.00e-03）",
        )

    # 拒否系: 空・範囲外・型違いを確認する

    def test_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            neo_lr_candidates_text([])

    def test_rejects_zero_negative_or_nonfinite(self):
        for values in [[0.0], [-1e-3], [1e-3, float("inf")], [float("nan")]]:
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    neo_lr_candidates_text(values)

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_lr_candidates_text((1e-3,))
        with self.assertRaises(TypeError):
            neo_lr_candidates_text([True])
        with self.assertRaises(TypeError):
            neo_lr_candidates_text(["1e-3"])


if __name__ == "__main__":
    unittest.main()
