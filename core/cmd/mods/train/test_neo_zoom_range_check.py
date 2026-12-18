import unittest

from neo_zoom_range_check import neo_zoom_range_check


class NeoZoomRangeCheckTest(unittest.TestCase):
    # 正常系: 50 以上 200 以下は ok にする

    def test_inside_range_is_ok(self):
        self.assertEqual(neo_zoom_range_check(100), {"ok": True, "problems": []})

    def test_boundaries_are_ok(self):
        self.assertTrue(neo_zoom_range_check(50)["ok"])
        self.assertTrue(neo_zoom_range_check(200)["ok"])

    # 拒否系: 範囲外は problems に理由を入れ、型違いは TypeError にする

    def test_outside_range_returns_problem(self):
        for zoom in (49, 201, -10):
            with self.subTest(zoom=zoom):
                result = neo_zoom_range_check(zoom)
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["拡大率の範囲外"])

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_zoom_range_check(100.0)
        with self.assertRaises(TypeError):
            neo_zoom_range_check(True)


if __name__ == "__main__":
    unittest.main()
