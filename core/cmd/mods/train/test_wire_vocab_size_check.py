# wire_vocab_size_check の run（utility_vocab_size_check_op）の振る舞いを確かめる単体試験。
# {"責務":"run が size=32000 で dict を返すこと、入力不正時に ValueError・TypeError を出すことを確かめる","処理":["正常系: size=32000 で戻り値が dict","異常系: size 無しで ValueError","異常系: size が文字列で ValueError","異常系: params が list で TypeError"],"引数":{},"戻り値":{"型":"なし","内容":"unittest のテストケースを提供する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う結果の時"}}
import unittest

from wire_vocab_size_check import run


# wire_vocab_size_check.run の試験をまとめるテストケース
class TestWireVocabSizeCheck(unittest.TestCase):
    # {"責務":"正常な size で dict が返ることを確かめる","処理":["size=32000 で run を呼ぶ","戻り値が dict であることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"戻り値が dict でない時"}}
    def test_size_32000_returns_dict(self):
        # 語彙サイズ 32000 は範囲内の正常な値
        result = run({"size": 32000})
        self.assertIsInstance(result, dict)

    # {"責務":"size が無い時に ValueError になることを確かめる","処理":["size を含まない dict で run を呼ぶ","ValueError が出ることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"ValueError が出ない時"}}
    def test_missing_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # {"責務":"size が文字列の時に ValueError になることを確かめる","処理":["size を文字列にして run を呼ぶ","ValueError が出ることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"ValueError が出ない時"}}
    def test_string_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"size": "32000"})

    # {"責務":"params が list の時に TypeError になることを確かめる","処理":["params を list にして run を呼ぶ","TypeError が出ることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"TypeError が出ない時"}}
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([32000])


if __name__ == "__main__":
    unittest.main()
