# 判断: 純粋関数の試験。副作用なし。

import unittest

from neo_data_pii_flag_label import neo_data_pii_flag_label


class TestNeoDataPiiFlagLabel(unittest.TestCase):
    # 正常系: True は疑いあり、False は疑いなし
    def test_bool_maps_to_label(self):
        self.assertEqual(neo_data_pii_flag_label(True), "疑いあり")
        self.assertEqual(neo_data_pii_flag_label(False), "疑いなし")

    # 型エラー: bool 以外（int の 1・0 を含む）は TypeError
    def test_non_bool_raises_type_error(self):
        for bad in (1, 0, None, "true", 1.0):
            with self.assertRaises(TypeError):
                neo_data_pii_flag_label(bad)


if __name__ == "__main__":
    unittest.main()
