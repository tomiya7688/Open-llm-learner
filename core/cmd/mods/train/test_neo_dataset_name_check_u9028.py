import unittest

from neo_dataset_name_check_u9028 import neo_dataset_name_check_u9028


class NeoDatasetNameCheckU9028Test(unittest.TestCase):
    # 正常系: 許される文字だけの名前が ok になることを確認する

    def test_allowed_characters_are_ok(self):
        self.assertEqual(
            neo_dataset_name_check_u9028("my-data_01"), {"ok": True, "problems": []}
        )

    # 範囲境界: 1 字と 64 字は ok、0 字と 65 字は NG になることを確認する

    def test_length_boundaries(self):
        self.assertTrue(neo_dataset_name_check_u9028("a")["ok"])
        self.assertTrue(neo_dataset_name_check_u9028("a" * 64)["ok"])
        self.assertFalse(neo_dataset_name_check_u9028("")["ok"])
        self.assertEqual(
            neo_dataset_name_check_u9028("a" * 65),
            {"ok": False, "problems": ["データ名の形式が違う"]},
        )

    def test_rejects_upper_case_and_space(self):
        self.assertFalse(neo_dataset_name_check_u9028("Data")["ok"])
        self.assertFalse(neo_dataset_name_check_u9028("my data")["ok"])

    # 型エラー: str 以外を拒否することを確認する

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_dataset_name_check_u9028(1)
