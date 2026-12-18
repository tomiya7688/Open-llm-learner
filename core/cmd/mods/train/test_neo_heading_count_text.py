import unittest

from neo_heading_count_text import heading_count_text


class HeadingCountTextTest(unittest.TestCase):
    # 正常系: 行頭が「#」の行だけを数えることを確認する

    def test_empty_string(self):
        self.assertEqual(heading_count_text(""), "見出し 0 個")

    def test_no_heading(self):
        self.assertEqual(heading_count_text("本文\n本文"), "見出し 0 個")

    def test_one_heading(self):
        self.assertEqual(heading_count_text("# 題名"), "見出し 1 個")

    def test_mixed_levels(self):
        text = "# 一\n本文\n## 二\n### 三"
        self.assertEqual(heading_count_text(text), "見出し 3 個")

    def test_hash_in_middle_of_line_not_counted(self):
        self.assertEqual(heading_count_text("本文 # 途中"), "見出し 0 個")

    def test_indented_hash_not_counted(self):
        self.assertEqual(heading_count_text("  # 字下げ"), "見出し 0 個")

    def test_hash_without_space_counted(self):
        self.assertEqual(heading_count_text("#題"), "見出し 1 個")

    def test_crlf_line_endings(self):
        self.assertEqual(heading_count_text("# a\r\nb\r\n# c\r\n"), "見出し 2 個")


class HeadingCountTextErrorTest(unittest.TestCase):
    # 異常系: 型違いは TypeError になることを確認する

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            heading_count_text(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            heading_count_text(1)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            heading_count_text(b"# a")

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            heading_count_text(["# a"])

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            heading_count_text(False)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            heading_count_text(0.5)

    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            heading_count_text({"text": "# a"})

    def test_tuple_raises_type_error(self):
        with self.assertRaises(TypeError):
            heading_count_text(("# a",))


if __name__ == "__main__":
    unittest.main()
