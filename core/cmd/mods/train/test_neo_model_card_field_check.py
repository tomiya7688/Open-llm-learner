import unittest

from neo_model_card_field_check import neo_model_card_field_check


class TestNeoModelCardFieldCheck(unittest.TestCase):
    # 正常系: 空でない項目は ok になる
    def test_normal_field_is_ok(self):
        self.assertEqual(neo_model_card_field_check("説明文"), {"ok": True, "problems": []})

    # 境界: 200 字ちょうどは ok、201 字は不正になる
    def test_boundary_length(self):
        self.assertTrue(neo_model_card_field_check("a" * 200)["ok"])
        self.assertEqual(neo_model_card_field_check("a" * 201), {"ok": False, "problems": ["項目が不正"]})

    # 境界: 空文字と空白だけの項目は不正になる
    def test_empty_is_problem(self):
        self.assertEqual(neo_model_card_field_check(""), {"ok": False, "problems": ["項目が不正"]})
        self.assertEqual(neo_model_card_field_check("   "), {"ok": False, "problems": ["項目が不正"]})

    # 型エラー: str 以外は TypeError になる
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_card_field_check(None)
        with self.assertRaises(TypeError):
            neo_model_card_field_check(10)


if __name__ == "__main__":
    unittest.main()
