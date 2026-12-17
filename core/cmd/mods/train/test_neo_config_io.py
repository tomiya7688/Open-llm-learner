# neo_config_io.normalize の試験。正常・不正・空の入力を確かめる。ネットワークは使わない。

import unittest

from neo_config_io import normalize


# {"責務":{"NormalizeTest":"normalize の既定値補完、型と範囲の確認、引数の非変更を試験する"},
#  "処理":["空の辞書と全鍵の指定を確かめる","許さない鍵、型違い、範囲外を確かめる","引数の辞書が変わらないことを確かめる"]}
class NormalizeTest(unittest.TestCase):

    # {"責務":{"test_empty_dict_gives_defaults":"空の辞書から既定値の全 6 鍵が返ることを確かめる"},
    #  "処理":["空の辞書で normalize を呼ぶ","既定値と一致するか確かめる"]}
    def test_empty_dict_gives_defaults(self):
        self.assertEqual(normalize({}), {
            "tier": "cpu_only",
            "layers": "MMMW MMMG",
            "mode": "idle",
            "cpu_count": 4,
            "checkpoint_every": 100,
            "max_checkpoints": 5,
        })

    # {"責務":{"test_given_values_kept":"与えられた値が既定値より優先されることを確かめる"},
    #  "処理":["一部の鍵を指定して呼ぶ","指定した値と既定値の補完を確かめる"]}
    def test_given_values_kept(self):
        result = normalize({"tier": "gpu", "cpu_count": 8})
        self.assertEqual(result["tier"], "gpu")
        self.assertEqual(result["cpu_count"], 8)
        self.assertEqual(result["mode"], "idle")

    # {"責務":{"test_empty_layers_allowed":"layers の空の文字列が許されることを確かめる"},
    #  "処理":["layers を空の文字列にして呼ぶ","空のまま返るか確かめる"]}
    def test_empty_layers_allowed(self):
        self.assertEqual(normalize({"layers": ""})["layers"], "")

    # {"責務":{"test_returns_new_dict":"引数と違う新しい辞書が返り、引数が変わらないことを確かめる"},
    #  "処理":["引数の辞書を用意して呼ぶ","戻り値が別の辞書か、引数が変わっていないか確かめる"]}
    def test_returns_new_dict(self):
        config = {"tier": "gpu"}
        result = normalize(config)
        self.assertIsNot(result, config)
        self.assertEqual(config, {"tier": "gpu"})

    # {"責務":{"test_unknown_key_raises":"許さない鍵が ValueError になることを確かめる"},
    #  "処理":["存在しない鍵を含めて呼ぶ","ValueError が出るか確かめる"]}
    def test_unknown_key_raises(self):
        with self.assertRaises(ValueError):
            normalize({"no_such_key": 1})

    # {"責務":{"test_range_raises":"整数の鍵が 1 未満の時に ValueError になることを確かめる"},
    #  "処理":["cpu_count=0、checkpoint_every=0、max_checkpoints=-1 で呼ぶ","ValueError が出るか確かめる"]}
    def test_range_raises(self):
        with self.assertRaises(ValueError):
            normalize({"cpu_count": 0})
        with self.assertRaises(ValueError):
            normalize({"checkpoint_every": 0})
        with self.assertRaises(ValueError):
            normalize({"max_checkpoints": -1})

    # {"責務":{"test_empty_tier_or_mode_raises":"tier と mode の空の文字列が ValueError になることを確かめる"},
    #  "処理":["tier と mode を空の文字列にして呼ぶ","ValueError が出るか確かめる"]}
    def test_empty_tier_or_mode_raises(self):
        with self.assertRaises(ValueError):
            normalize({"tier": ""})
        with self.assertRaises(ValueError):
            normalize({"mode": ""})

    # {"責務":{"test_type_errors":"値の型が違う時に TypeError になることを確かめる"},
    #  "処理":["文字列の鍵に数値、整数の鍵に文字列を渡す","TypeError が出るか確かめる"]}
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            normalize({"tier": 1})
        with self.assertRaises(TypeError):
            normalize({"cpu_count": "4"})
        with self.assertRaises(TypeError):
            normalize({"layers": None})

    # {"責務":{"test_bool_is_not_int":"bool が整数の鍵で TypeError になることを確かめる"},
    #  "処理":["cpu_count=True で呼ぶ","TypeError が出るか確かめる"]}
    def test_bool_is_not_int(self):
        with self.assertRaises(TypeError):
            normalize({"cpu_count": True})

    # {"責務":{"test_config_must_be_dict":"辞書でない入力が TypeError になることを確かめる"},
    #  "処理":["リストと None を渡す","TypeError が出るか確かめる"]}
    def test_config_must_be_dict(self):
        with self.assertRaises(TypeError):
            normalize([])
        with self.assertRaises(TypeError):
            normalize(None)


if __name__ == "__main__":
    unittest.main()
