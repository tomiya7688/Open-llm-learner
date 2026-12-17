import unittest

from neo_badge_text import badge_text


class BadgeTextTest(unittest.TestCase):
    # 正常系: 3 つの状態がそれぞれの文言に変換されることを確認する

    def test_running_becomes_jikko_chu(self):
        self.assertEqual(badge_text("running"), "実行中")

    def test_stopped_becomes_teishi(self):
        self.assertEqual(badge_text("stopped"), "停止")

    def test_failed_becomes_shippai(self):
        self.assertEqual(badge_text("failed"), "失敗")

    # 境界値: 空文字・大文字違い・前後の空白は未知の状態として扱うことを確認する

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            badge_text("")

    def test_uppercase_is_not_accepted(self):
        with self.assertRaises(ValueError):
            badge_text("Running")

    def test_surrounding_space_is_not_accepted(self):
        with self.assertRaises(ValueError):
            badge_text("failed ")

    # 値エラー: 対応表に無い状態は ValueError にすることを確認する

    def test_unknown_state_raises_value_error(self):
        with self.assertRaises(ValueError):
            badge_text("paused")

    # 型エラー: str 以外（None・数値・bool）は TypeError にすることを確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            badge_text(None)
        with self.assertRaises(TypeError):
            badge_text(1)
        with self.assertRaises(TypeError):
            badge_text(True)


if __name__ == "__main__":
    unittest.main()
