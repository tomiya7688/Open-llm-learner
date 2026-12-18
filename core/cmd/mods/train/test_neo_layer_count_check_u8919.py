import unittest

from neo_layer_count_check_u8919 import neo_layer_count_check_u8919


class NeoLayerCountCheckU8919Test(unittest.TestCase):
    # 正常系: 範囲内なら ok になることを確認する

    def test_ok_inside_range(self):
        self.assertEqual(neo_layer_count_check_u8919(24), {"ok": True, "problems": []})

    # 範囲境界: 1 と 128 は ok、0 と 129 は範囲外になることを確認する

    def test_boundaries(self):
        self.assertEqual(neo_layer_count_check_u8919(1), {"ok": True, "problems": []})
        self.assertEqual(neo_layer_count_check_u8919(128), {"ok": True, "problems": []})
        self.assertEqual(
            neo_layer_count_check_u8919(0),
            {"ok": False, "problems": ["層数が範囲外"]},
        )
        self.assertEqual(
            neo_layer_count_check_u8919(129),
            {"ok": False, "problems": ["層数が範囲外"]},
        )

    # 型エラー: bool・float・str を拒否することを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_layer_count_check_u8919(True)
        with self.assertRaises(TypeError):
            neo_layer_count_check_u8919(12.0)
        with self.assertRaises(TypeError):
            neo_layer_count_check_u8919("12")


if __name__ == "__main__":
    unittest.main()
