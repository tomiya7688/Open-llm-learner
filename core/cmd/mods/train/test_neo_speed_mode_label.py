# 判断: 純粋関数。副作用なし。
import unittest

from neo_speed_mode_label import neo_speed_mode_label


class TestNeoSpeedModeLabel(unittest.TestCase):
    # 正常系: 三つの識別子がそれぞれの日本語になる

    def test_labels(self):
        self.assertEqual(neo_speed_mode_label("eco"), "省資源")
        self.assertEqual(neo_speed_mode_label("balanced"), "標準")
        self.assertEqual(neo_speed_mode_label("fast"), "最速")

    # 範囲境界: 表に無い値（大文字や空文字を含む）は ValueError

    def test_unknown_value_raises_value_error(self):
        for value in ("", "ECO", "slow", "fast "):
            with self.assertRaises(ValueError):
                neo_speed_mode_label(value)

    # 型エラー: 文字列でない値は TypeError

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_speed_mode_label(None)
        with self.assertRaises(TypeError):
            neo_speed_mode_label(2)


if __name__ == "__main__":
    unittest.main()
