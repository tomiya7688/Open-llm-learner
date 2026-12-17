import unittest

from neo_zip_name_check import zip_name_check


class ZipNameCheckTest(unittest.TestCase):
    # 正常系: .zip で終わる名前が通ることを確認する

    def test_plain_zip_name_is_ok(self):
        self.assertEqual(zip_name_check("model.zip"), {"ok": True, "problems": []})

    def test_uppercase_extension_is_ok(self):
        self.assertTrue(zip_name_check("MODEL.ZIP")["ok"])

    def test_mixed_case_extension_is_ok(self):
        self.assertTrue(zip_name_check("data.Zip")["ok"])

    # 境界値: 空・空白・拡張子だけの名前の扱いを確認する

    def test_empty_name_is_reported(self):
        result = zip_name_check("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_whitespace_only_name_is_reported(self):
        result = zip_name_check("   ")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_extension_only_name_is_ok(self):
        # 「.zip」だけの名前は拡張子の条件を満たすので、ここでは ok とする
        self.assertTrue(zip_name_check(".zip")["ok"])

    # 値の問題: 別の拡張子や「.zip」を含むだけの名前は問題になることを確認する

    def test_other_extension_is_reported(self):
        result = zip_name_check("model.tar.gz")
        self.assertFalse(result["ok"])
        self.assertIn("拡張子が .zip ではありません", result["problems"])

    def test_zip_in_middle_is_not_extension(self):
        self.assertFalse(zip_name_check("model.zip.bak")["ok"])

    # 型エラー: None と bytes は TypeError になることを確認する

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            zip_name_check(None)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            zip_name_check(b"model.zip")


if __name__ == "__main__":
    unittest.main()
