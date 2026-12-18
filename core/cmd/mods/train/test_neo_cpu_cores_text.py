import unittest

from neo_cpu_cores_text import cpu_cores_text


class CpuCoresTextTest(unittest.TestCase):
    # 正常系: 2 以上は「N コア使用」、1 は「1 コアのみ」にする

    def test_shows_core_count(self):
        self.assertEqual(cpu_cores_text(8), "8 コア使用")
        self.assertEqual(cpu_cores_text(2), "2 コア使用")

    def test_one_core_has_special_wording(self):
        self.assertEqual(cpu_cores_text(1), "1 コアのみ")

    # 範囲境界: 下限の 1 と、その直下の 0 を確認する

    def test_boundary_lower_is_one(self):
        self.assertEqual(cpu_cores_text(1), "1 コアのみ")
        with self.assertRaises(ValueError):
            cpu_cores_text(0)

    # 拒否系: 型違い（bool を含む）と負の値を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            cpu_cores_text(True)
        with self.assertRaises(TypeError):
            cpu_cores_text(2.0)
        with self.assertRaises(TypeError):
            cpu_cores_text("4")

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            cpu_cores_text(-1)


if __name__ == "__main__":
    unittest.main()
