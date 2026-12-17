import unittest

from neo_model_family_check import neo_model_family_check


class NeoModelFamilyCheckTest(unittest.TestCase):
    # 正常系: 既知の系統が ok になることを確認する

    def test_transformer_is_ok(self):
        self.assertEqual(neo_model_family_check("transformer"), {"ok": True, "problems": []})

    def test_gru_is_ok(self):
        self.assertEqual(neo_model_family_check("gru"), {"ok": True, "problems": []})

    def test_ngram_is_ok(self):
        self.assertEqual(neo_model_family_check("ngram"), {"ok": True, "problems": []})

    def test_hybrid_is_ok(self):
        self.assertEqual(neo_model_family_check("hybrid"), {"ok": True, "problems": []})

    def test_result_has_ok_and_problems_keys(self):
        self.assertEqual(set(neo_model_family_check("gru").keys()), {"ok", "problems"})

    def test_problems_is_empty_list_when_ok(self):
        self.assertEqual(neo_model_family_check("hybrid")["problems"], [])

    def test_unknown_family_is_not_ok(self):
        self.assertEqual(neo_model_family_check("lstm"), {"ok": False, "problems": ["未知の系統"]})

    def test_uppercase_is_not_accepted(self):
        self.assertFalse(neo_model_family_check("GRU")["ok"])

    # 異常系: 型違いと空文字の扱いを確認する

    def test_empty_string_is_unknown(self):
        self.assertFalse(neo_model_family_check("")["ok"])

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_family_check(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_family_check(1)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_family_check(True)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_family_check(["gru"])

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_family_check(b"gru")

    def test_whitespace_padded_name_is_unknown(self):
        self.assertFalse(neo_model_family_check(" gru ")["ok"])

    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_family_check({"name": "gru"})


if __name__ == "__main__":
    unittest.main()
