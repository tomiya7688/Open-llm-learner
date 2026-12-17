import unittest

from neo_tag_list_check import neo_tag_list_check


class NeoTagListCheckTest(unittest.TestCase):
    # 正常系: 件数と長さが範囲内の例を確認する

    def test_single_tag_is_ok(self):
        self.assertEqual(neo_tag_list_check(["a"]), {"ok": True, "problems": []})

    def test_twenty_tags_is_ok(self):
        self.assertTrue(neo_tag_list_check(["t"] * 20)["ok"])

    def test_one_char_tag_is_ok(self):
        self.assertTrue(neo_tag_list_check(["x"])["ok"])

    def test_thirty_two_char_tag_is_ok(self):
        self.assertTrue(neo_tag_list_check(["a" * 32])["ok"])

    def test_mixed_tags_is_ok(self):
        self.assertTrue(neo_tag_list_check(["nlp", "ja", "small-model"])["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_tag_list_check(["nlp"])["problems"], [])

    def test_failure_result_has_message(self):
        result = neo_tag_list_check([])
        self.assertEqual(result["problems"], ["タグの件数か長さが範囲外"])

    def test_returns_dict_with_ok_key(self):
        self.assertIn("ok", neo_tag_list_check(["nlp"]))

    # 拒否系: 件数・長さの範囲外と型違いを確認する

    def test_empty_list_is_not_ok(self):
        self.assertFalse(neo_tag_list_check([])["ok"])

    def test_twenty_one_tags_is_not_ok(self):
        self.assertFalse(neo_tag_list_check(["t"] * 21)["ok"])

    def test_empty_tag_string_is_not_ok(self):
        self.assertFalse(neo_tag_list_check([""])["ok"])

    def test_thirty_three_char_tag_is_not_ok(self):
        self.assertFalse(neo_tag_list_check(["a" * 33])["ok"])

    def test_one_bad_tag_fails_whole_list(self):
        self.assertFalse(neo_tag_list_check(["ok", "a" * 40])["ok"])

    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_tag_list_check("nlp")

    def test_non_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_tag_list_check(["nlp", 3])

    def test_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_tag_list_check([True])


if __name__ == "__main__":
    unittest.main()
