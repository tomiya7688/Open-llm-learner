# tah_resource_plan の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"予算に収まる窓と精度の選択、不足時の理由、不正な入力を試験する"}}
import unittest

from tah_resource_plan import plan


class PlanTest(unittest.TestCase):
    # {"責務":{"PlanTest":"plan の正常・境界・不正な入力を試験する"}}

    # 正常な例: 予算が十分なら、窓は最大（1024 以下で最大）、精度は最も高い (16,16)
    def test_large_budget_picks_max_window_and_precision(self):
        result = plan(10 ** 9, 1024, "WG", 2, 8)
        self.assertTrue(result["ok"])
        self.assertEqual(result["window"], 1024)
        self.assertEqual((result["key_bits"], result["value_bits"]), (16, 16))
        self.assertEqual(result["predicted_bytes"], 131072)

    # 正常な例: 窓を優先する。予算 69632 では窓 1024 のまま精度を (8,8) に下げる
    def test_window_is_preferred_over_precision(self):
        result = plan(69632, 1024, "WG", 2, 8)
        self.assertTrue(result["ok"])
        self.assertEqual(result["window"], 1024)
        self.assertEqual((result["key_bits"], result["value_bits"]), (8, 8))
        self.assertEqual(result["predicted_bytes"], 65536)

    # 正常な例: 窓 64 だけが収まる予算では、(8,4) を選ぶ（26112 バイト）
    def test_tight_budget_picks_smallest_window(self):
        result = plan(26112, 1024, "WG", 2, 8)
        self.assertTrue(result["ok"])
        self.assertEqual(result["window"], 64)
        self.assertEqual((result["key_bits"], result["value_bits"]), (8, 4))
        self.assertEqual(result["predicted_bytes"], 26112)

    # 境界: 重みの量は予算から引いて考える（26112 + 500 の予算で重み 500 なら同じ結果）
    def test_weight_bytes_are_subtracted(self):
        result = plan(26112 + 500, 1024, "WG", 2, 8, weight_bytes=500)
        self.assertTrue(result["ok"])
        self.assertEqual(result["window"], 64)
        self.assertEqual(result["predicted_bytes"], 26612)

    # 境界: 文脈長が 64 未満なら、窓の候補は文脈長だけになる
    def test_short_context_uses_context_as_window(self):
        result = plan(10 ** 9, 10, "G", 1, 8)
        self.assertTrue(result["ok"])
        self.assertEqual(result["window"], 10)

    # 境界: 文脈長がちょうど 8192 なら、窓 8192 を候補にする
    def test_largest_window_candidate(self):
        result = plan(10 ** 12, 8192, "W", 1, 8)
        self.assertEqual(result["window"], 8192)

    # 不足: 予算に一つも収まらない時は ok=False、最小の設定と必要な最小量を理由に入れる
    def test_insufficient_budget_reports_minimum(self):
        result = plan(26111, 1024, "WG", 2, 8)
        self.assertFalse(result["ok"])
        self.assertEqual(result["window"], 64)
        self.assertEqual((result["key_bits"], result["value_bits"]), (8, 4))
        self.assertEqual(result["predicted_bytes"], 26112)
        self.assertIn("必要な最小は 26112 バイト", result["reason"])

    # 不正: 予算から重みを引いて負になる時は ValueError
    def test_negative_budget_after_weights_raises(self):
        with self.assertRaises(ValueError):
            plan(100, 1024, "G", 1, 8, weight_bytes=200)
        with self.assertRaises(ValueError):
            plan(-1, 1024, "G", 1, 8)

    # 不正: 文脈長・頭の数・次元が 1 未満なら ValueError
    def test_zero_dimensions_raise(self):
        with self.assertRaises(ValueError):
            plan(100, 0, "G", 1, 8)
        with self.assertRaises(ValueError):
            plan(100, 1024, "G", 0, 8)
        with self.assertRaises(ValueError):
            plan(100, 1024, "G", 1, 0)

    # 不正: 層の配置が不正（M・W・G 以外、空）なら ValueError
    def test_invalid_pattern_raises(self):
        with self.assertRaises(ValueError):
            plan(10 ** 9, 1024, "MX", 1, 8)
        with self.assertRaises(ValueError):
            plan(10 ** 9, 1024, "", 1, 8)

    # 不正: 整数でない引数（bool・文字列）は TypeError
    def test_non_int_arguments_raise_type_error(self):
        with self.assertRaises(TypeError):
            plan("1", 1024, "G", 1, 8)
        with self.assertRaises(TypeError):
            plan(True, 1024, "G", 1, 8)


if __name__ == "__main__":
    unittest.main()
