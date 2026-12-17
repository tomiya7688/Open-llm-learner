# tah_config の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"設定辞書の必須キー・範囲・型・層の数の一致を、正常・境界・不正の入力で試験する"}}
import unittest

from tah_config import validate_config


def _valid_config():
    # 正常な設定の雛形（各試験は一部だけを書き換えて使う）
    return {"n_layers": 4, "pattern": "MMMG", "heads": 8, "head_dim": 64, "context": 4096}


class ValidateConfigTest(unittest.TestCase):
    # {"責務":{"ValidateConfigTest":"validate_config の正常・境界・不正な設定を試験する"}}

    # 正常な例: 雛形の設定は問題なし
    def test_valid_config_has_no_problems(self):
        result = validate_config(_valid_config())
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 範囲の上端と下端は通る（n_layers 512・heads 128・head_dim 512、および heads 1・head_dim 8）
    def test_boundary_values_are_accepted(self):
        big = {"n_layers": 512, "pattern": "M" * 512, "heads": 128, "head_dim": 512, "context": 1}
        small = {"n_layers": 1, "pattern": "G", "heads": 1, "head_dim": 8, "context": 1}
        self.assertTrue(validate_config(big)["ok"])
        self.assertTrue(validate_config(small)["ok"])

    # 境界: 範囲の外側（n_layers 513・heads 129・head_dim 4 と 520・head_dim 12・context 0）は問題になる
    def test_out_of_range_values_are_reported(self):
        cases = [
            dict(_valid_config(), n_layers=513),
            dict(_valid_config(), heads=129),
            dict(_valid_config(), heads=0),
            dict(_valid_config(), head_dim=4),
            dict(_valid_config(), head_dim=520),
            dict(_valid_config(), head_dim=12),
            dict(_valid_config(), context=0),
        ]
        for config in cases:
            result = validate_config(config)
            self.assertFalse(result["ok"])
            self.assertTrue(result["problems"])

    # 境界: pattern の層の数が n_layers と違うと問題になる
    def test_layer_count_mismatch_is_reported(self):
        result = validate_config(dict(_valid_config(), pattern="MMMW MMMG MM"))
        self.assertFalse(result["ok"])
        self.assertTrue(any("一致しません" in p for p in result["problems"]))

    # 不正: 設定が辞書でなければ、例外にせず問題に理由を入れる
    def test_non_dict_config_is_reported(self):
        result = validate_config(None)
        self.assertFalse(result["ok"])
        self.assertTrue(result["problems"])

    # 不正: 型が違う値（文字列の n_layers、bool の n_layers、数の pattern）は問題になる
    def test_wrong_types_are_reported(self):
        cases = [
            dict(_valid_config(), n_layers="4"),
            dict(_valid_config(), n_layers=True),
            dict(_valid_config(), pattern=4),
            dict(_valid_config(), heads=8.0),
        ]
        for config in cases:
            result = validate_config(config)
            self.assertFalse(result["ok"])

    # 不正: 必須キーが無い、または pattern に M・W・G 以外の文字があると問題になる
    def test_missing_key_and_bad_pattern_are_reported(self):
        config = _valid_config()
        del config["heads"]
        self.assertFalse(validate_config(config)["ok"])
        self.assertFalse(validate_config(dict(_valid_config(), pattern="MMXG"))["ok"])


if __name__ == "__main__":
    unittest.main()
