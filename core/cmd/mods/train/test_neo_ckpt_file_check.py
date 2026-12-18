import unittest
from pathlib import Path

from neo_ckpt_file_check import neo_ckpt_file_check


class NeoCkptFileCheckTest(unittest.TestCase):
    # 正常系: 末尾が .ckpt のファイル名は ok になることを確認する

    def test_simple_name(self):
        result = neo_ckpt_file_check("model.ckpt")
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    def test_step_name(self):
        self.assertTrue(neo_ckpt_file_check("step_000100.ckpt")["ok"])

    def test_multiple_dots(self):
        self.assertTrue(neo_ckpt_file_check("a.b.ckpt")["ok"])

    def test_relative_path(self):
        self.assertTrue(neo_ckpt_file_check("run/2026/last.ckpt")["ok"])

    def test_hyphen_name(self):
        self.assertTrue(neo_ckpt_file_check("checkpoint-final.ckpt")["ok"])

    def test_short_name(self):
        self.assertTrue(neo_ckpt_file_check("x.ckpt")["ok"])

    def test_japanese_name(self):
        self.assertTrue(neo_ckpt_file_check("モデル.ckpt")["ok"])

    def test_ok_result_has_bool(self):
        result = neo_ckpt_file_check("final.ckpt")
        self.assertIs(result["ok"], True)

    # 異常系: 別の拡張子、大文字、空白や型違いを確認する

    def test_other_extension_is_not_ok(self):
        result = neo_ckpt_file_check("model.pt")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_backup_suffix_is_not_ok(self):
        self.assertFalse(neo_ckpt_file_check("model.ckpt.bak")["ok"])

    def test_uppercase_extension_is_not_ok(self):
        self.assertFalse(neo_ckpt_file_check("model.CKPT")["ok"])

    def test_empty_name_is_not_ok(self):
        self.assertFalse(neo_ckpt_file_check("")["ok"])

    def test_no_extension_is_not_ok(self):
        self.assertFalse(neo_ckpt_file_check("model")["ok"])

    def test_trailing_space_is_not_ok(self):
        self.assertFalse(neo_ckpt_file_check("model.ckpt ")["ok"])

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_ckpt_file_check(None)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_ckpt_file_check(b"model.ckpt")

    def test_rejects_path_object(self):
        with self.assertRaises(TypeError):
            neo_ckpt_file_check(Path("model.ckpt"))

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_ckpt_file_check(5)


if __name__ == "__main__":
    unittest.main()
