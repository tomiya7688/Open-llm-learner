"""image_input_check モジュールの試験です。標準ライブラリの unittest を使います。"""

import unittest

from image_input_check import check_input


def _valid(**overrides):
    """正常な入力の既定値に上書きを加えた引数の dict を返します。"""
    # 既定値は全項目が規則を満たす組み合わせです。
    args = {"prompt": "a red fox", "width": 512, "height": 512, "steps": 20, "cfg": 7.0}
    args.update(overrides)
    return args


class CheckInputTest(unittest.TestCase):
    """check_input の判定と正規化を確認する試験です。"""

    def test_valid_input_is_ok(self):
        # 正常な入力が問題無しで通り、値がそのまま正規化されることを確認します。
        result = check_input(**_valid())
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertEqual(
            result["normalized"],
            {"width": 512, "height": 512, "steps": 20, "cfg": 7.0},
        )

    def test_empty_prompt_is_rejected(self):
        # 空白だけの prompt が問題として記録されることを確認します。
        result = check_input(**_valid(prompt="   "))
        self.assertFalse(result["ok"])
        self.assertTrue(any("prompt が空" in p for p in result["problems"]))

    def test_prompt_at_max_length_is_ok(self):
        # 2000 文字ちょうどの prompt が通ることを確認します。
        result = check_input(**_valid(prompt="a" * 2000))
        self.assertTrue(result["ok"])

    def test_prompt_over_max_length_is_rejected(self):
        # 2001 文字の prompt が問題として記録されることを確認します。
        result = check_input(**_valid(prompt="a" * 2001))
        self.assertFalse(result["ok"])
        self.assertTrue(any("2000 文字以下" in p for p in result["problems"]))

    def test_width_not_multiple_of_8_is_rounded_down(self):
        # 幅 515 が 8 の倍数の 512 に切り捨てられ、問題が記録されることを確認します。
        result = check_input(**_valid(width=515))
        self.assertFalse(result["ok"])
        self.assertEqual(result["normalized"]["width"], 512)
        self.assertTrue(any("width は 8 の倍数" in p for p in result["problems"]))

    def test_height_not_multiple_of_8_is_rounded_down(self):
        # 高さ 1001 が 1000 に切り捨てられることを確認します。
        result = check_input(**_valid(height=1001))
        self.assertEqual(result["normalized"]["height"], 1000)
        self.assertFalse(result["ok"])

    def test_width_below_minimum_is_clamped(self):
        # 幅 100 が下限の 256 に収められ、範囲外の問題が記録されることを確認します。
        result = check_input(**_valid(width=100))
        self.assertEqual(result["normalized"]["width"], 256)
        self.assertTrue(any("width は 256 以上" in p for p in result["problems"]))

    def test_height_above_maximum_is_clamped(self):
        # 高さ 4096 が上限の 2048 に収められることを確認します。
        result = check_input(**_valid(height=4096))
        self.assertEqual(result["normalized"]["height"], 2048)
        self.assertFalse(result["ok"])

    def test_size_boundaries_are_ok(self):
        # 下限 256 と上限 2048 のちょうどの値が通ることを確認します。
        result = check_input(**_valid(width=256, height=2048))
        self.assertTrue(result["ok"])
        self.assertEqual(result["normalized"]["width"], 256)
        self.assertEqual(result["normalized"]["height"], 2048)

    def test_steps_boundaries_are_ok(self):
        # steps の下限 1 と上限 150 が通ることを確認します。
        self.assertTrue(check_input(**_valid(steps=1))["ok"])
        self.assertTrue(check_input(**_valid(steps=150))["ok"])

    def test_steps_out_of_range_is_clamped(self):
        # steps 0 は 1 に、steps 151 は 150 に収められることを確認します。
        low = check_input(**_valid(steps=0))
        high = check_input(**_valid(steps=151))
        self.assertEqual(low["normalized"]["steps"], 1)
        self.assertEqual(high["normalized"]["steps"], 150)
        self.assertFalse(low["ok"])
        self.assertFalse(high["ok"])

    def test_cfg_boundaries_are_ok(self):
        # cfg の下限 1.0 と上限 20.0 が通ることを確認します。
        self.assertTrue(check_input(**_valid(cfg=1.0))["ok"])
        self.assertTrue(check_input(**_valid(cfg=20.0))["ok"])

    def test_cfg_out_of_range_is_clamped(self):
        # cfg 0.5 は 1.0 に、cfg 25 は 20.0 に収められることを確認します。
        low = check_input(**_valid(cfg=0.5))
        high = check_input(**_valid(cfg=25))
        self.assertEqual(low["normalized"]["cfg"], 1.0)
        self.assertEqual(high["normalized"]["cfg"], 20.0)
        self.assertIsInstance(high["normalized"]["cfg"], float)

    def test_int_cfg_is_accepted_as_float(self):
        # 整数の cfg 7 が float 7.0 として正規化されることを確認します。
        result = check_input(**_valid(cfg=7))
        self.assertTrue(result["ok"])
        self.assertEqual(result["normalized"]["cfg"], 7.0)

    def test_bool_width_is_rejected_with_value_error(self):
        # bool の幅が整数として扱われず、ValueError になることを確認します。
        with self.assertRaises(ValueError):
            check_input(**_valid(width=True))

    def test_bool_steps_is_rejected_with_value_error(self):
        # bool の steps が ValueError になることを確認します。
        with self.assertRaises(ValueError):
            check_input(**_valid(steps=False))

    def test_bool_cfg_is_rejected_with_value_error(self):
        # bool の cfg が ValueError になることを確認します。
        with self.assertRaises(ValueError):
            check_input(**_valid(cfg=True))

    def test_string_steps_is_rejected_with_japanese_message(self):
        # 文字列の steps が日本語の ValueError になることを確認します。
        with self.assertRaisesRegex(ValueError, "steps は整数"):
            check_input(**_valid(steps="20"))

    def test_non_finite_cfg_is_rejected(self):
        # NaN の cfg が有限の数でないとして ValueError になることを確認します。
        with self.assertRaisesRegex(ValueError, "有限の数"):
            check_input(**_valid(cfg=float("nan")))

    def test_multiple_problems_are_all_reported(self):
        # 複数の項目が規則を外れた時、問題がすべて集められることを確認します。
        result = check_input("", 515, 100, 0, 25.0)
        self.assertFalse(result["ok"])
        self.assertGreaterEqual(len(result["problems"]), 5)
        self.assertEqual(
            result["normalized"],
            {"width": 512, "height": 256, "steps": 1, "cfg": 20.0},
        )


if __name__ == "__main__":
    unittest.main()
