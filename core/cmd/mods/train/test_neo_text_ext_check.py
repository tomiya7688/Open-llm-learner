import unittest

from neo_text_ext_check import neo_text_ext_check


class NeoTextExtCheckTest(unittest.TestCase):
    # 正常系: 対応する 5 種の拡張子を確認する

    def test_supported_extensions_are_ok(self):
        for ext in ("txt", "md", "csv", "jsonl", "json"):
            with self.subTest(ext=ext):
                self.assertEqual(neo_text_ext_check(ext), {"ok": True, "problems": []})

    # 拒否系: 未対応の拡張子と型違いを確認する

    def test_unsupported_extension_has_problem(self):
        self.assertEqual(
            neo_text_ext_check("pdf"),
            {"ok": False, "problems": ["未対応の形式"]},
        )
        self.assertEqual(
            neo_text_ext_check(""),
            {"ok": False, "problems": ["未対応の形式"]},
        )

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_text_ext_check(None)
        with self.assertRaises(TypeError):
            neo_text_ext_check(1)


if __name__ == "__main__":
    unittest.main()
