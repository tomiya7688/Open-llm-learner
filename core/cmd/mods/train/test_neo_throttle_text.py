import unittest

from neo_throttle_text import throttle_text


class ThrottleTextTest(unittest.TestCase):
    # 正常系: 三つの段階がそれぞれの表示になることを確認する

    def test_maps_known_stages(self):
        self.assertEqual(throttle_text("none"), "抑制なし")
        self.assertEqual(throttle_text("light"), "軽い抑制")
        self.assertEqual(throttle_text("heavy"), "強い抑制")

    # 値エラー系: 登録外の文字列は ValueError にする（表記ゆれも含む）

    def test_unknown_stage_raises_value_error(self):
        for stage in ("medium", "", "None", "NONE", " none"):
            with self.assertRaises(ValueError):
                throttle_text(stage)

    def test_error_message_lists_allowed_stages(self):
        with self.assertRaises(ValueError) as ctx:
            throttle_text("medium")
        self.assertIn("none, light, heavy", str(ctx.exception))

    # 型エラー系: str 以外は TypeError にする

    def test_rejects_non_str(self):
        for stage in (None, 0, b"none", ["none"]):
            with self.assertRaises(TypeError):
                throttle_text(stage)

    def test_returns_str_type(self):
        self.assertIsInstance(throttle_text("light"), str)

    def test_outputs_are_distinct(self):
        outputs = {throttle_text(s) for s in ("none", "light", "heavy")}
        self.assertEqual(len(outputs), 3)

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            throttle_text("")

    def test_none_object_is_type_error_not_value_error(self):
        with self.assertRaises(TypeError):
            throttle_text(None)


if __name__ == "__main__":
    unittest.main()
