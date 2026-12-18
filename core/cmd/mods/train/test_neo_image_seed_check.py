import unittest

from neo_image_seed_check import neo_image_seed_check


class NeoImageSeedCheckTest(unittest.TestCase):
    # 正常系: 許容範囲の両端を確認する

    def test_ok_at_bounds(self):
        self.assertEqual(neo_image_seed_check(0), {"ok": True, "problems": []})
        self.assertEqual(neo_image_seed_check(2147483647), {"ok": True, "problems": []})

    # 拒否系: 範囲外は problems で返し、型違いは TypeError にする

    def test_out_of_range_reports_problem(self):
        self.assertEqual(neo_image_seed_check(-1), {"ok": False, "problems": ["シードの範囲外"]})
        self.assertEqual(neo_image_seed_check(2147483648), {"ok": False, "problems": ["シードの範囲外"]})

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_image_seed_check(True)
        with self.assertRaises(TypeError):
            neo_image_seed_check("1")


if __name__ == "__main__":
    unittest.main()
