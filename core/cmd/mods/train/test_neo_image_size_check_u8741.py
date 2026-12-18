import unittest

from neo_image_size_check_u8741 import neo_image_size_check_u8741


class NeoImageSizeCheckU8741Test(unittest.TestCase):
    # 正常系: 上限以下と上限ちょうどを確認する

    def test_ok_at_or_below_limit(self):
        self.assertEqual(neo_image_size_check_u8741(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_image_size_check_u8741(1024 * 1024, 1), {"ok": True, "problems": []})

    # 拒否系: 上限超えと範囲外・型違いを確認する

    def test_over_limit_reports_problem(self):
        self.assertEqual(
            neo_image_size_check_u8741(1024 * 1024 + 1, 1),
            {"ok": False, "problems": ["画像が大きすぎる"]},
        )

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_image_size_check_u8741(-1, 1)
        with self.assertRaises(ValueError):
            neo_image_size_check_u8741(0, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_image_size_check_u8741(True, 1)
        with self.assertRaises(TypeError):
            neo_image_size_check_u8741(1, 1.0)


if __name__ == "__main__":
    unittest.main()
