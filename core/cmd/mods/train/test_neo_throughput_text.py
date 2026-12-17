"""neo_throughput_text の試験。"""

import unittest

from neo_throughput_text import throughput_line


# {
#   "責務": "throughput_line の正常系と拒否系を検査する",
#   "処理": "丸めと桁区切りの確認、値の範囲違い、型違い（bool を含む）を個別に確かめる"
# }
class ThroughputLineTest(unittest.TestCase):

    # {"責務": "四捨五入と3桁区切りの表示を確かめる"}
    def test_formats_with_rounding_and_separator(self):
        self.assertEqual(throughput_line(1234, 1.0), "毎秒 1,234 トークン")
        self.assertEqual(throughput_line(1000, 3.0), "毎秒 333 トークン")
        self.assertEqual(throughput_line(5, 2.0), "毎秒 3 トークン")
        self.assertEqual(throughput_line(0, 1), "毎秒 0 トークン")

    # {"責務": "負のトークン数、非有限・0以下の秒数を ValueError で拒否することを確かめる"}
    def test_rejects_bad_values(self):
        with self.assertRaises(ValueError):
            throughput_line(-1, 1.0)
        with self.assertRaises(ValueError):
            throughput_line(10, 0)
        with self.assertRaises(ValueError):
            throughput_line(10, float("nan"))

    # {"責務": "型違い（bool を含む）を TypeError で拒否することを確かめる"}
    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            throughput_line(True, 1.0)
        with self.assertRaises(TypeError):
            throughput_line(10, "1")


if __name__ == "__main__":
    unittest.main()
