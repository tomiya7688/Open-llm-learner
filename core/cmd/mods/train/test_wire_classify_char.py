# wire_classify_char の run を確かめる単体試験（unittest）。
# {"責務":{"module":"wire_classify_char.run の正常系と異常系（ValueError・TypeError）を確かめる"},
#  "処理":["ひらがなと ASCII の 1 文字で kind を持つ dict が返ることを確かめる","ch が無い・長さ 2 の文字列では ValueError になることを確かめる","params が list の時は TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から起動される"},
#  "戻り値":{"型":"なし","内容":"unittest の結果を標準出力へ出す"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"期待と異なる結果の時（unittest が失敗として報告する）"}}
import unittest

from wire_classify_char import run


class TestWireClassifyChar(unittest.TestCase):
    # {"責務":"ひらがな・ASCII の正常系を確かめる","処理":["「あ」を渡して dict と kind を確かめる","「a」を渡して dict と kind を確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"kind が無い時"}}
    def test_hiragana_and_ascii_return_kind(self):
        # ひらがな 1 文字は kind を持つ dict になること
        result = run({"ch": "あ"})
        self.assertIsInstance(result, dict)
        self.assertIn("kind", result)
        self.assertEqual(result["kind"], "hiragana")

        # ASCII 1 文字も kind を持つ dict になること
        result = run({"ch": "a"})
        self.assertIsInstance(result, dict)
        self.assertIn("kind", result)
        self.assertEqual(result["kind"], "latin")

    # {"責務":"ch が無い時の異常系を確かめる","処理":["ch を持たない dict を渡して ValueError を確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"ValueError が出ない時"}}
    def test_missing_ch_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # {"責務":"長さ 2 の文字列の異常系を確かめる","処理":["長さ 2 の文字列を ch に渡して ValueError を確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"ValueError が出ない時"}}
    def test_two_char_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"ch": "ab"})

    # {"責務":"params が list の時の異常系を確かめる","処理":["list を渡して TypeError を確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"TypeError が出ない時"}}
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["ch", "a"])


if __name__ == "__main__":
    unittest.main()
