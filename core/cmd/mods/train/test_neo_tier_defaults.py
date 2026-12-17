# neo_tier_defaults の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"資源の階層ごとの既定値、不正な階層の拒否、空の入力を試験する"}}
import unittest

from neo_tier_defaults import tier_defaults


class TierDefaultsTest(unittest.TestCase):
    # {"責務":{"TierDefaultsTest":"tier_defaults の正常な対応表と拒否する入力を試験する"}}

    # 試験名: 各階層が仕様どおりの層配置と実行モードを返す
    def test_each_tier_matches_spec(self):
        # cpu_only は MMMG と idle（最後の層は全体注意）
        self.assertEqual(tier_defaults("cpu_only"), {"layers": "MMMG", "mode": "idle"})
        # gpu_low と gpu_mid は同じ配置で idle
        self.assertEqual(tier_defaults("gpu_low"), {"layers": "MMMW MMMG", "mode": "idle"})
        self.assertEqual(tier_defaults("gpu_mid"), {"layers": "MMMW MMMG", "mode": "idle"})
        # gpu_high は配置が長く full
        self.assertEqual(
            tier_defaults("gpu_high"),
            {"layers": "MMMW MMMG MMMW MMMG", "mode": "full"},
        )

    # 試験名: 戻り値を変えても次の呼び出しの既定値は変わらない
    def test_returned_dict_is_a_copy(self):
        # 戻り値を書き換える
        first = tier_defaults("gpu_high")
        first["layers"] = "changed"
        first["mode"] = "changed"
        # 次の呼び出しは元の既定値を返す
        second = tier_defaults("gpu_high")
        self.assertEqual(second, {"layers": "MMMW MMMG MMMW MMMG", "mode": "full"})

    # 試験名: 戻り値はちょうど layers と mode の 2 キーを持つ
    def test_result_has_only_layers_and_mode(self):
        self.assertEqual(set(tier_defaults("cpu_only").keys()), {"layers", "mode"})

    # 試験名: 未知の階層は ValueError になる
    def test_unknown_tier_raises_value_error(self):
        for bad in ["gpu_ultra", "CPU_ONLY", "cpu", "gpu-low"]:
            with self.subTest(tier=bad):
                with self.assertRaises(ValueError):
                    tier_defaults(bad)

    # 試験名: 空の文字列は ValueError になる
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            tier_defaults("")

    # 試験名: 文字列以外は TypeError になる
    def test_non_string_raises_type_error(self):
        for bad in [None, 1, ["gpu_low"], {"tier": "gpu_low"}, b"gpu_low"]:
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    tier_defaults(bad)


if __name__ == "__main__":
    unittest.main()
