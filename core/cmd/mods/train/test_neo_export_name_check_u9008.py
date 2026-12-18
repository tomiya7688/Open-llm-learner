import unittest

from neo_export_name_check_u9008 import neo_export_name_check_u9008


class NeoExportNameCheckU9008Test(unittest.TestCase):
    # 正常系: 英小文字で始まり、英小文字・数字・ハイフンだけの名前は ok になることを確認する

    def test_valid_names_are_ok(self):
        self.assertEqual(
            neo_export_name_check_u9008("my-model-2"),
            {"ok": True, "problems": []},
        )
        self.assertEqual(
            neo_export_name_check_u9008("a"),
            {"ok": True, "problems": []},
        )

    # 範囲境界: 字数の上限（64 字）と先頭・文字種の境界を確かめる

    def test_length_boundary(self):
        self.assertTrue(neo_export_name_check_u9008("a" * 64)["ok"])
        self.assertFalse(neo_export_name_check_u9008("a" * 65)["ok"])

    def test_rejects_bad_first_char_or_charset(self):
        bad_names = ["", "1model", "-model", "Model", "my_model", "my model", "モデル", "my.model"]
        for name in bad_names:
            with self.subTest(name=name):
                self.assertEqual(
                    neo_export_name_check_u9008(name),
                    {"ok": False, "problems": ["名前の形式が違う"]},
                )

    # 型エラー: str 以外（bool を含む）は TypeError になることを確認する

    def test_rejects_non_str_with_type_error(self):
        with self.assertRaises(TypeError):
            neo_export_name_check_u9008(None)
        with self.assertRaises(TypeError):
            neo_export_name_check_u9008(True)
        with self.assertRaises(TypeError):
            neo_export_name_check_u9008(10)


if __name__ == "__main__":
    unittest.main()
