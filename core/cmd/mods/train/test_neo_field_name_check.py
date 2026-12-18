import unittest

from neo_field_name_check import neo_field_name_check


class NeoFieldNameCheckTest(unittest.TestCase):
    # 正常系: 形式に合う項目名を確認する

    def test_valid_names(self):
        self.assertTrue(neo_field_name_check("text"))
        self.assertTrue(neo_field_name_check("_id"))
        self.assertTrue(neo_field_name_check("a" * 32))

    # 拒否系: 形式に合わない項目名と型違いを確認する

    def test_invalid_names(self):
        self.assertFalse(neo_field_name_check(""))
        self.assertFalse(neo_field_name_check("1abc"))
        self.assertFalse(neo_field_name_check("a-b"))
        self.assertFalse(neo_field_name_check("a" * 33))
        self.assertFalse(neo_field_name_check("name\n"))

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_field_name_check(None)
        with self.assertRaises(TypeError):
            neo_field_name_check(1)


if __name__ == "__main__":
    unittest.main()
