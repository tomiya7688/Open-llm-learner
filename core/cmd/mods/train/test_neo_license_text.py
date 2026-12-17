# neo_license_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ライセンス符号の日本語表記、未知の符号と型違いの拒否を試験する"}}
import unittest

from neo_license_text import license_label


class LicenseLabelTest(unittest.TestCase):
    # {"責務":{"LicenseLabelTest":"license_label の対応表の結果と、拒否する入力を試験する"}}

    # 試験名: 4 件の符号が仕様どおりの表示名になる
    def test_known_codes_map_to_labels(self):
        self.assertEqual(license_label("apache-2.0"), "Apache-2.0")
        self.assertEqual(license_label("mit"), "MIT")
        self.assertEqual(license_label("cc-by-4.0"), "CC BY 4.0")
        self.assertEqual(license_label("unknown"), "ライセンス不明")

    # 試験名: 同じ符号を繰り返し渡しても同じ結果になる
    def test_same_code_gives_same_label(self):
        self.assertEqual(license_label("mit"), license_label("mit"))

    # 試験名: 対応表にない符号は ValueError になる
    def test_unknown_code_raises_value_error(self):
        with self.assertRaises(ValueError):
            license_label("gpl-3.0")

    # 試験名: 大文字や前後の空白を含む符号は完全一致しないので ValueError になる
    def test_case_and_space_are_not_normalized(self):
        with self.assertRaises(ValueError):
            license_label("MIT")
        with self.assertRaises(ValueError):
            license_label(" mit")

    # 試験名: 空文字は対応表にないので ValueError になる
    def test_empty_code_raises_value_error(self):
        with self.assertRaises(ValueError):
            license_label("")

    # 試験名: str でない値は TypeError になる
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            license_label(None)
        with self.assertRaises(TypeError):
            license_label(1)


if __name__ == "__main__":
    unittest.main()
