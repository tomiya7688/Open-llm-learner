import unittest

from neo_resident_mb_text import neo_resident_mb_text


class ResidentMbTextTest(unittest.TestCase):
    # 正常系: 常駐量の表示を確認する

    def test_formats_mb(self):
        self.assertEqual(neo_resident_mb_text(512), "常駐 512 MB")

    # 範囲境界: 0 は有効、負は拒否する

    def test_accepts_zero_and_rejects_negative(self):
        self.assertEqual(neo_resident_mb_text(0), "常駐 0 MB")
        with self.assertRaises(ValueError):
            neo_resident_mb_text(-1)

    # 型エラー: float と bool を拒否する

    def test_rejects_float_and_bool(self):
        with self.assertRaises(TypeError):
            neo_resident_mb_text(1.0)
        with self.assertRaises(TypeError):
            neo_resident_mb_text(True)


if __name__ == "__main__":
    unittest.main()
