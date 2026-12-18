# 判断: 純粋関数の試験。副作用なし。

import unittest

from neo_data_license_label import neo_data_license_label


class TestNeoDataLicenseLabel(unittest.TestCase):
    # 正常系: 5 つの符号が表示名になる
    def test_known_codes_map_to_labels(self):
        self.assertEqual(neo_data_license_label("own"), "自作")
        self.assertEqual(neo_data_license_label("cc0"), "CC0")
        self.assertEqual(neo_data_license_label("cc_by"), "CC BY")
        self.assertEqual(neo_data_license_label("cc_by_sa"), "CC BY-SA")
        self.assertEqual(neo_data_license_label("other"), "その他")

    # 範囲外: 対応しない符号は ValueError（大文字や空白を含む）
    def test_unknown_code_raises_value_error(self):
        for bad in ("OWN", " cc0", "mit", ""):
            with self.assertRaises(ValueError):
                neo_data_license_label(bad)

    # 型エラー: str 以外（bool を含む）は TypeError
    def test_non_str_raises_type_error(self):
        for bad in (None, 1, True, ["cc0"]):
            with self.assertRaises(TypeError):
                neo_data_license_label(bad)


if __name__ == "__main__":
    unittest.main()
