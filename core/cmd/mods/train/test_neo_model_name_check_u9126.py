import unittest

from neo_model_name_check_u9126 import neo_model_name_check_u9126


class TestNeoModelNameCheckU9126(unittest.TestCase):
    # 正常系: 英数字・ハイフン・アンダースコア・ドットだけの名前は ok になる
    def test_normal_name_is_ok(self):
        self.assertEqual(neo_model_name_check_u9126("llama-3_1.8B"), {"ok": True, "problems": []})

    # 境界: 1 字と 80 字は ok、0 字と 81 字は不正になる
    def test_boundary_length(self):
        self.assertTrue(neo_model_name_check_u9126("a")["ok"])
        self.assertTrue(neo_model_name_check_u9126("a" * 80)["ok"])
        self.assertEqual(neo_model_name_check_u9126(""), {"ok": False, "problems": ["モデル名が不正"]})
        self.assertEqual(neo_model_name_check_u9126("a" * 81), {"ok": False, "problems": ["モデル名が不正"]})

    # 境界: 使えない文字や末尾の改行を含む名前は不正になる
    def test_invalid_characters(self):
        self.assertEqual(neo_model_name_check_u9126("a b"), {"ok": False, "problems": ["モデル名が不正"]})
        self.assertEqual(neo_model_name_check_u9126("a/b"), {"ok": False, "problems": ["モデル名が不正"]})
        self.assertFalse(neo_model_name_check_u9126("abc\n")["ok"])

    # 型エラー: str 以外は TypeError になる
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_name_check_u9126(1)
        with self.assertRaises(TypeError):
            neo_model_name_check_u9126(None)


if __name__ == "__main__":
    unittest.main()
