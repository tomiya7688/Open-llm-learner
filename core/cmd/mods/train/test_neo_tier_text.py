# neo_tier_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"4 種の符号の日本語名・未知の符号・型の誤りを試験する"}}
import unittest

from neo_tier_text import tier_label


class TierLabelTest(unittest.TestCase):
    # {"責務":{"TierLabelTest":"tier_label の日本語名と拒否する入力を試験する"}}

    # 試験名: 4 種の符号は対応する日本語名になる
    def test_known_tiers_have_labels(self):
        self.assertEqual(tier_label("cpu_only"), "CPU のみ")
        self.assertEqual(tier_label("gpu_low"), "GPU（低）")
        self.assertEqual(tier_label("gpu_mid"), "GPU（中）")
        self.assertEqual(tier_label("gpu_high"), "GPU（高）")

    # 試験名: 同じ符号を繰り返し渡しても結果は変わらない
    def test_repeated_call_is_stable(self):
        self.assertEqual(tier_label("gpu_mid"), tier_label("gpu_mid"))

    # 試験名: 未知の符号は ValueError になる
    def test_unknown_tier_raises_value_error(self):
        with self.assertRaises(ValueError):
            tier_label("gpu_ultra")

    # 試験名: 大文字や前後の空白は補正せず、ValueError になる
    def test_case_is_not_normalized(self):
        with self.assertRaises(ValueError):
            tier_label("GPU_LOW")

    # 試験名: str 以外の型は TypeError になる
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            tier_label(None)
        with self.assertRaises(TypeError):
            tier_label(2)


if __name__ == "__main__":
    unittest.main()
