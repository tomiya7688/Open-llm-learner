import unittest

from neo_caption_length_check import caption_length_check


class CaptionLengthCheckTest(unittest.TestCase):
    # 正常系: 範囲内の文字数が ok になることを確認する

    def test_empty_caption_is_ok(self):
        self.assertEqual(caption_length_check(""), {"ok": True, "problems": []})

    def test_one_char_is_ok(self):
        self.assertTrue(caption_length_check("a")["ok"])

    def test_typical_caption_is_ok(self):
        self.assertTrue(caption_length_check("学習の途中経過")["ok"])

    def test_499_chars_is_ok(self):
        self.assertTrue(caption_length_check("a" * 499)["ok"])

    def test_500_chars_boundary_is_ok(self):
        self.assertEqual(caption_length_check("a" * 500), {"ok": True, "problems": []})

    def test_multiline_caption_is_ok(self):
        self.assertTrue(caption_length_check("一行目\n二行目")["ok"])

    def test_spaces_count_as_chars(self):
        self.assertTrue(caption_length_check(" " * 500)["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(caption_length_check("短い")["problems"], [])

    # 拒否系: 上限超えと型違いを確認する

    def test_501_chars_is_not_ok(self):
        self.assertEqual(
            caption_length_check("a" * 501),
            {"ok": False, "problems": ["キャプションが長すぎる"]},
        )

    def test_long_caption_is_not_ok(self):
        self.assertFalse(caption_length_check("a" * 1000)["ok"])

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            caption_length_check(True)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            caption_length_check(10)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            caption_length_check(None)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            caption_length_check(["a"])

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            caption_length_check(b"abc")

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            caption_length_check(1.5)


if __name__ == "__main__":
    unittest.main()
