import unittest

from neo_data_file_kind_check import neo_data_file_kind_check


class NeoDataFileKindCheckTest(unittest.TestCase):
    # 正常系: 4 種の記号は ok
    def test_ok(self):
        for kind in ["txt", "md", "jsonl", "csv"]:
            self.assertEqual(neo_data_file_kind_check(kind), {"ok": True, "problems": []})

    # 範囲外: 近い文字列や空は problems に入る
    def test_out_of_range(self):
        for bad in ["", "json", "CSV", "xlsx"]:
            result = neo_data_file_kind_check(bad)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 型エラー: None・bytes・整数は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_file_kind_check(None)
        with self.assertRaises(TypeError):
            neo_data_file_kind_check(b"csv")
        with self.assertRaises(TypeError):
            neo_data_file_kind_check(3)


if __name__ == "__main__":
    unittest.main()
