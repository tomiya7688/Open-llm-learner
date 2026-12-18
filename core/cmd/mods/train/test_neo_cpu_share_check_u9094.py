import unittest

from neo_cpu_share_check_u9094 import neo_cpu_share_check_u9094


class TestNeoCpuShareCheckU9094(unittest.TestCase):
    # 正常系: 使う数が全体以下なら ok
    def test_within_total(self):
        self.assertEqual(neo_cpu_share_check_u9094(4, 8), {"ok": True, "problems": []})

    # 境界: 使う数が全体と同じなら ok、1 つ超えると問題
    def test_boundary(self):
        self.assertTrue(neo_cpu_share_check_u9094(8, 8)["ok"])
        self.assertEqual(neo_cpu_share_check_u9094(9, 8),
                         {"ok": False, "problems": ["コア数が多すぎる"]})

    # 境界: 最小の 1 は受け付ける
    def test_minimum(self):
        self.assertTrue(neo_cpu_share_check_u9094(1, 1)["ok"])

    # 型エラー: bool・float は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_cpu_share_check_u9094(True, 4)
        with self.assertRaises(TypeError):
            neo_cpu_share_check_u9094(2, 4.0)

    # 範囲外（0 以下）は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            neo_cpu_share_check_u9094(0, 4)
        with self.assertRaises(ValueError):
            neo_cpu_share_check_u9094(1, 0)


if __name__ == "__main__":
    unittest.main()
