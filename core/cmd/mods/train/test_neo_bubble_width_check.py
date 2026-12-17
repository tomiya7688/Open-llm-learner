import unittest

from neo_bubble_width_check import check_bubble_width


class BubbleWidthCheckTest(unittest.TestCase):
    # 正常系: 範囲内と境界の値が ok になることを確認する

    def test_lower_bound_is_ok(self):
        self.assertEqual(check_bubble_width(20), {"ok": True, "problems": []})

    def test_upper_bound_is_ok(self):
        self.assertEqual(check_bubble_width(120), {"ok": True, "problems": []})

    def test_just_inside_lower_bound_is_ok(self):
        self.assertEqual(check_bubble_width(21), {"ok": True, "problems": []})

    def test_just_inside_upper_bound_is_ok(self):
        self.assertEqual(check_bubble_width(119), {"ok": True, "problems": []})

    def test_middle_value_is_ok(self):
        self.assertEqual(check_bubble_width(50), {"ok": True, "problems": []})

    def test_hundred_is_ok(self):
        self.assertEqual(check_bubble_width(100), {"ok": True, "problems": []})

    def test_seventy_is_ok(self):
        self.assertEqual(check_bubble_width(70), {"ok": True, "problems": []})

    def test_ninety_nine_is_ok(self):
        self.assertEqual(check_bubble_width(99), {"ok": True, "problems": []})

    # 拒否系: 範囲外は問題つきで返り、型違いは TypeError になることを確認する

    def test_just_below_lower_bound_is_out_of_range(self):
        self.assertEqual(check_bubble_width(19), {"ok": False, "problems": ["範囲外"]})

    def test_just_above_upper_bound_is_out_of_range(self):
        self.assertEqual(check_bubble_width(121), {"ok": False, "problems": ["範囲外"]})

    def test_zero_is_out_of_range(self):
        self.assertEqual(check_bubble_width(0), {"ok": False, "problems": ["範囲外"]})

    def test_negative_is_out_of_range(self):
        self.assertEqual(check_bubble_width(-1), {"ok": False, "problems": ["範囲外"]})

    def test_large_value_is_out_of_range(self):
        self.assertEqual(check_bubble_width(200), {"ok": False, "problems": ["範囲外"]})

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            check_bubble_width(True)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            check_bubble_width(50.0)

    def test_rejects_string_and_none(self):
        with self.assertRaises(TypeError):
            check_bubble_width("50")
        with self.assertRaises(TypeError):
            check_bubble_width(None)


if __name__ == "__main__":
    unittest.main()
