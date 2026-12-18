import unittest

from neo_dataset_format_check import neo_dataset_format_check


class NeoDatasetFormatCheckTest(unittest.TestCase):
    # 正常系: 対応する 4 形式は ok になることを確認する

    def test_supported_formats_are_ok(self):
        for fmt in ("jsonl", "txt", "csv", "md"):
            with self.subTest(fmt=fmt):
                self.assertEqual(
                    neo_dataset_format_check(fmt), {"ok": True, "problems": []}
                )

    # 範囲外: 未対応の形式は problems に理由が入ることを確認する

    def test_unsupported_format_reports_problem(self):
        for fmt in ("parquet", "", "CSV", "json"):
            with self.subTest(fmt=fmt):
                self.assertEqual(
                    neo_dataset_format_check(fmt),
                    {"ok": False, "problems": ["データ形式が未対応"]},
                )

    # 型違い: str 以外は TypeError になることを確認する

    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_format_check(None)
        with self.assertRaises(TypeError):
            neo_dataset_format_check(["jsonl"])
        with self.assertRaises(TypeError):
            neo_dataset_format_check(False)


if __name__ == "__main__":
    unittest.main()
