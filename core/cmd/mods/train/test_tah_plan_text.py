# tah_plan_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"利用者向けの文の作成、MB の小数 1 桁、収まらない時の文、不正な入力を試験する"}}
import unittest

from tah_plan_text import plan_to_text


def _plan(**overrides):
    # 試験用の資源プランの辞書を作る（上書きした項目だけ変える）
    base = {
        "ok": True,
        "window": 1024,
        "key_bits": 8,
        "value_bits": 4,
        "predicted_bytes": 3 * 1024 * 1024 + 512 * 1024,
        "reason": "予算に収まる設定を選んだ",
    }
    base.update(overrides)
    return base


class PlanToTextTest(unittest.TestCase):
    # {"責務":{"PlanToTextTest":"plan_to_text の正常・境界・不正な入力を試験する"}}

    # 正常な例: 収まる時は窓・精度・MB（小数 1 桁）を含む文になる
    def test_ok_plan_describes_setting_and_mb(self):
        text = plan_to_text(_plan())
        self.assertEqual(
            text,
            "窓 1024、キー 8 ビット、値 4 ビットで、予測 3.5 MB に収まります。",
        )

    # 境界の例: 予測量が 0 バイトなら 0.0 MB と表す
    def test_zero_bytes_is_zero_mb(self):
        text = plan_to_text(_plan(predicted_bytes=0))
        self.assertIn("予測 0.0 MB に収まります。", text)

    # 境界の例: 収まらない時は「予算に収まりません。」と理由を含む文になる
    def test_not_ok_plan_includes_reason(self):
        text = plan_to_text(_plan(
            ok=False,
            predicted_bytes=100,
            reason="予算が足りない。必要な最小は 100 バイト",
        ))
        self.assertTrue(text.startswith("予算に収まりません。"))
        self.assertIn("予算が足りない。必要な最小は 100 バイト", text)

    # 不正な例: 必須のキーが無いと ValueError
    def test_missing_key_raises_value_error(self):
        plan = _plan()
        del plan["reason"]
        with self.assertRaises(ValueError):
            plan_to_text(plan)

    # 不正な例: ok が bool でない、または辞書でないと TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            plan_to_text(_plan(ok=1))
        with self.assertRaises(TypeError):
            plan_to_text(["not", "a", "dict"])
        with self.assertRaises(TypeError):
            plan_to_text(_plan(window=True))

    # 不正な例: 予測量が負なら ValueError
    def test_negative_predicted_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            plan_to_text(_plan(predicted_bytes=-1))
