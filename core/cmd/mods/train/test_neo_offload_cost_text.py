# 判断: 純粋関数。副作用なし。
import unittest

from neo_offload_cost_text import neo_offload_cost_text


class TestNeoOffloadCostText(unittest.TestCase):
    # 正常系: 3 方式がそれぞれ想定の文言になる
    def test_正常系(self):
        self.assertEqual(neo_offload_cost_text("none"), "速い")
        self.assertEqual(neo_offload_cost_text("cpu"), "やや遅い")
        self.assertEqual(neo_offload_cost_text("disk"), "遅い")

    # 境界: 大文字・前後の空白は仕様外なので ValueError になる
    def test_境界_大文字と空白は拒否(self):
        for bad in ["NONE", "Cpu", " disk", "", "gpu"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    neo_offload_cost_text(bad)

    # 型エラー: str 以外（bool を含む）は TypeError
    def test_型エラー(self):
        for bad in [None, 1, 0.0, True, b"none", ["none"]]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_offload_cost_text(bad)


if __name__ == "__main__":
    unittest.main()
