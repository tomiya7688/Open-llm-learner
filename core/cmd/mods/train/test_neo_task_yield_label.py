# 判断: 純粋関数。副作用なし。
import unittest

from neo_task_yield_label import neo_task_yield_label


class TestNeoTaskYieldLabel(unittest.TestCase):
    # 正常系: 三つの識別子がそれぞれの日本語になる

    def test_labels(self):
        self.assertEqual(neo_task_yield_label("none"), "譲らない")
        self.assertEqual(neo_task_yield_label("pause"), "一時停止")
        self.assertEqual(neo_task_yield_label("release"), "資源を解放")

    # 範囲境界: 表に無い値（大文字や空文字を含む）は ValueError

    def test_unknown_value_raises_value_error(self):
        for value in ("", "NONE", "stop", "release "):
            with self.assertRaises(ValueError):
                neo_task_yield_label(value)

    # 型エラー: 文字列でない値は TypeError

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_task_yield_label(None)
        with self.assertRaises(TypeError):
            neo_task_yield_label(1)


if __name__ == "__main__":
    unittest.main()
