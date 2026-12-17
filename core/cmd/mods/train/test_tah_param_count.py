# tah_param_count の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"パラメータ数の見積りを、手計算の値と正常・境界・不正の入力で試験する"}}
import unittest

from tah_param_count import estimate_params


class EstimateParamsTest(unittest.TestCase):
    # {"責務":{"EstimateParamsTest":"estimate_params の見積り値と入力の検査を試験する"}}

    # 正常な例: d = 2×8 = 16、1 層は 12×256 = 3072。M・G 各 1 層と埋め込み 100×16 = 1600
    def test_normal_estimate(self):
        config = {"n_layers": 2, "pattern": "MG", "heads": 2, "head_dim": 8, "context": 128, "vocab": 100}
        result = estimate_params(config)
        self.assertEqual(result["per_layer_type"], {"M": 3072, "W": 0, "G": 3072})
        self.assertEqual(result["embedding"], 1600)
        self.assertEqual(result["total"], 7744)

    # 境界: 種類の合計と埋め込みを足すと、全体の合計と一致する（M 2 層・W 1 層・G 1 層）
    def test_total_equals_sum_of_parts(self):
        config = {"n_layers": 4, "pattern": "MMMW", "heads": 1, "head_dim": 8, "context": 64, "vocab": 10}
        result = estimate_params(config)
        # d = 8、1 層 = 12×64 = 768。M 3 層 = 2304、W 1 層 = 768、埋め込み 10×8 = 80
        self.assertEqual(result["per_layer_type"], {"M": 2304, "W": 768, "G": 0})
        self.assertEqual(result["embedding"], 80)
        parts = sum(result["per_layer_type"].values()) + result["embedding"]
        self.assertEqual(result["total"], parts)
        self.assertIsInstance(result["total"], int)

    # 境界: 語彙数が 1 でも計算できる
    def test_vocab_of_one_is_accepted(self):
        config = {"n_layers": 1, "pattern": "G", "heads": 1, "head_dim": 8, "context": 1, "vocab": 1}
        result = estimate_params(config)
        self.assertEqual(result["embedding"], 8)
        self.assertEqual(result["total"], 8 + 768)

    # 不正: vocab が無い・0 以下は ValueError
    def test_missing_or_small_vocab_raises(self):
        base = {"n_layers": 1, "pattern": "G", "heads": 1, "head_dim": 8, "context": 1}
        with self.assertRaises(ValueError):
            estimate_params(base)
        with self.assertRaises(ValueError):
            estimate_params(dict(base, vocab=0))

    # 不正: vocab が整数でない（文字列・bool）時は TypeError
    def test_non_int_vocab_raises_type_error(self):
        base = {"n_layers": 1, "pattern": "G", "heads": 1, "head_dim": 8, "context": 1}
        with self.assertRaises(TypeError):
            estimate_params(dict(base, vocab="100"))
        with self.assertRaises(TypeError):
            estimate_params(dict(base, vocab=True))

    # 不正: 設定が辞書でなければ TypeError、設定に問題があれば ValueError
    def test_invalid_config_raises(self):
        with self.assertRaises(TypeError):
            estimate_params([1, 2])
        with self.assertRaises(ValueError):
            estimate_params({"n_layers": 1, "pattern": "G", "heads": 0, "head_dim": 8, "context": 1, "vocab": 10})


if __name__ == "__main__":
    unittest.main()
