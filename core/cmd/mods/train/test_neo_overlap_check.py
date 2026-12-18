import unittest

from neo_overlap_check import neo_overlap_check


class NeoOverlapCheckTest(unittest.TestCase):
    # 正常系: 重なりがチャンク長未満なら ok を確認する

    def test_ok_when_overlap_less_than_chunk(self):
        self.assertEqual(neo_overlap_check(10, 3), {"ok": True, "problems": []})
        self.assertEqual(neo_overlap_check(10, 0), {"ok": True, "problems": []})

    # 境界と拒否系: 重なりがチャンク長以上の場合を確認する

    def test_problem_when_overlap_reaches_chunk(self):
        self.assertEqual(
            neo_overlap_check(10, 10),
            {"ok": False, "problems": ["重なりが大きすぎる"]},
        )
        self.assertEqual(
            neo_overlap_check(10, 12),
            {"ok": False, "problems": ["重なりが大きすぎる"]},
        )

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_overlap_check(0, 0)
        with self.assertRaises(ValueError):
            neo_overlap_check(10, -1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_overlap_check(True, 0)
        with self.assertRaises(TypeError):
            neo_overlap_check(10, 1.5)


if __name__ == "__main__":
    unittest.main()
