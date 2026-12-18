import unittest

from neo_offload_mode_label import neo_offload_mode_label


class OffloadModeLabelTest(unittest.TestCase):
    # 正常系: 3 つの方式の表示名を確認する

    def test_maps_each_mode(self):
        self.assertEqual(neo_offload_mode_label("none"), "なし")
        self.assertEqual(neo_offload_mode_label("cpu"), "CPU へ退避")
        self.assertEqual(neo_offload_mode_label("disk"), "ディスクへ退避")

    # 範囲境界: 対応表に無い値は拒否する（大文字小文字も区別する）

    def test_rejects_unknown_mode(self):
        with self.assertRaises(ValueError):
            neo_offload_mode_label("gpu")
        with self.assertRaises(ValueError):
            neo_offload_mode_label("NONE")
        with self.assertRaises(ValueError):
            neo_offload_mode_label("")

    # 型エラー: 文字列以外を拒否する

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_label(None)
        with self.assertRaises(TypeError):
            neo_offload_mode_label(1)


if __name__ == "__main__":
    unittest.main()
