import unittest

from neo_model_name_check_u9021 import neo_model_name_check_u9021


class TestNeoModelNameCheckU9021(unittest.TestCase):
    # 正常系: 空でない名前は ok になる
    def test_normal_name_is_ok(self):
        self.assertEqual(neo_model_name_check_u9021("alpha"), {"ok": True, "problems": []})

    # 境界: 80 字ちょうどは ok、81 字は形式違いになる
    def test_boundary_length(self):
        self.assertTrue(neo_model_name_check_u9021("a" * 80)["ok"])
        self.assertEqual(
            neo_model_name_check_u9021("a" * 81),
            {"ok": False, "problems": ["名前の形式が違う"]},
        )

    # 境界: 空文字は形式違いとして problems に入る
    def test_empty_name_is_problem(self):
        self.assertEqual(
            neo_model_name_check_u9021(""),
            {"ok": False, "problems": ["名前の形式が違う"]},
        )

    # 型エラー: str 以外は TypeError になる
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_name_check_u9021(1)
        with self.assertRaises(TypeError):
            neo_model_name_check_u9021(None)


if __name__ == "__main__":
    unittest.main()
