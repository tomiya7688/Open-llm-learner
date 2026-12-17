# tah_dense_baseline の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"全体注意の基準設定の選び方、パラメータ数の一致、入力の検査を試験する"}}
import unittest

from tah_dense_baseline import match_dense_config
from tah_param_count import estimate_params


# 試験用の TAH 設定（MMMW MMMG の 8 層、頭 4、頭の次元 16）
def _tah_config(**overrides):
    config = {
        "n_layers": 8,
        "pattern": "MMMW MMMG",
        "heads": 4,
        "head_dim": 16,
        "context": 1024,
        "vocab": 1000,
    }
    config.update(overrides)
    return config


class MatchDenseConfigTest(unittest.TestCase):
    # {"責務":{"MatchDenseConfigTest":"match_dense_config の正常・境界・不正の入力を試験する"}}

    # 試験名: 基準は全て G の配置になり、頭の数だけが変わる（正常）
    def test_dense_pattern_and_only_heads_change(self):
        tah = _tah_config()
        result = match_dense_config(tah)
        config = result["config"]
        self.assertEqual(config["pattern"], "GGGG GGGG")
        self.assertEqual(config["head_dim"], 16)
        self.assertEqual(config["n_layers"], 8)
        self.assertEqual(estimate_params(config)["total"], result["baseline_params"])

    # 試験名: 差は最も近い候補のもので、他の頭の数より悪くない（正常）
    def test_difference_is_minimal_over_heads(self):
        tah = _tah_config()
        result = match_dense_config(tah)
        best = abs(result["difference"])
        for heads in range(1, 65):
            candidate = dict(tah, heads=heads, pattern="GGGG GGGG")
            gap = abs(estimate_params(candidate)["total"] - result["target_params"])
            self.assertLessEqual(best, gap)
        self.assertEqual(result["difference"], result["baseline_params"] - result["target_params"])

    # 試験名: 入力の辞書は書き換えない（副作用なし）
    def test_input_is_not_modified(self):
        tah = _tah_config()
        before = dict(tah)
        match_dense_config(tah)
        self.assertEqual(tah, before)

    # 試験名: 層が 1 つだけでも動く（境界）
    def test_single_layer(self):
        tah = _tah_config(n_layers=1, pattern="G")
        result = match_dense_config(tah)
        self.assertEqual(result["config"]["pattern"], "G")
        self.assertGreaterEqual(result["config"]["heads"], 1)
        self.assertLessEqual(result["config"]["heads"], 64)

    # 試験名: vocab が無い TAH 設定は ValueError
    def test_missing_vocab_rejected(self):
        tah = _tah_config()
        del tah["vocab"]
        with self.assertRaises(ValueError):
            match_dense_config(tah)

    # 試験名: 辞書でない入力は TypeError
    def test_non_dict_rejected(self):
        with self.assertRaises(TypeError):
            match_dense_config([1, 2, 3])


if __name__ == "__main__":
    unittest.main()
