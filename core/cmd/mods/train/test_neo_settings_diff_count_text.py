# 判断: 純粋関数。副作用なし。
import unittest

from neo_settings_diff_count_text import neo_settings_diff_count_text


class TestNeoSettingsDiffCountText(unittest.TestCase):
    # 正常系: 1 件以上は「N 件変更」
    def test_normal(self):
        self.assertEqual(neo_settings_diff_count_text(3), "3 件変更")

    # 境界: 0 件は「変更なし」
    def test_zero(self):
        self.assertEqual(neo_settings_diff_count_text(0), "変更なし")

    # 境界: 1 件は単数でも「1 件変更」
    def test_one(self):
        self.assertEqual(neo_settings_diff_count_text(1), "1 件変更")

    # 境界: 負の数は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_settings_diff_count_text(-1)

    # 型エラー: int 以外と bool は TypeError
    def test_type_error(self):
        for bad in (None, "3", 1.0, True, False):
            with self.assertRaises(TypeError):
                neo_settings_diff_count_text(bad)


if __name__ == "__main__":
    unittest.main()
