# 判断: 純粋関数。副作用なし。
import unittest

from neo_idle_yield_text import neo_idle_yield_text


class TestNeoIdleYieldText(unittest.TestCase):
    # 正常系: True は他の作業優先、False は学習優先
    def test_正常系(self):
        self.assertEqual(neo_idle_yield_text(True), "他の作業を優先")
        self.assertEqual(neo_idle_yield_text(False), "学習を優先")

    # 境界: 文言の出力は 2 種類だけで、同じ入力は同じ結果になる
    def test_境界_同じ入力は同じ結果(self):
        self.assertEqual(neo_idle_yield_text(True), neo_idle_yield_text(True))
        self.assertNotEqual(neo_idle_yield_text(True), neo_idle_yield_text(False))

    # 型エラー: bool 以外（int の 1 や 0、None、str を含む）は TypeError
    def test_型エラー(self):
        for bad in [1, 0, None, "True", 1.0]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_idle_yield_text(bad)


if __name__ == "__main__":
    unittest.main()
