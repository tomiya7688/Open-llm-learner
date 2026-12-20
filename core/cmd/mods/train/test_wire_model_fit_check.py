# wire_model_fit_check の操作（utility_model_fit_check_op）の入出力と、不正な入力の扱いを確かめる試験。
# {"責務":"run が判定 dict を返すこと、必須項目の欠落・型違い・dict 以外の params を正しく拒否することを確かめる","処理":["正常な数値で dict が返ることを確かめる","model_gb の欠落で ValueError になることを確かめる","avail_gb が文字列で ValueError になることを確かめる","params が list で TypeError になることを確かめる"],"引数":{"なし":"unittest から実行される"},"戻り値":{"型":"なし","内容":"unittest の結果で合否を返す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest が報告する"}}
import unittest

from wire_model_fit_check import OP_NAME, run


class WireModelFitCheckTest(unittest.TestCase):
    # {"責務":"正常な入力で dict が返ることを確かめる","処理":["model_gb=4.0, avail_gb=8.0 で run を呼ぶ","戻り値が dict であることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"アサーションで合否を返す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"戻り値が dict でない時"}}
    def test_returns_dict_for_valid_params(self):
        result = run({"model_gb": 4.0, "avail_gb": 8.0})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # {"責務":"操作の名前が規格どおりであることを確かめる","処理":["OP_NAME を比べる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"アサーションで合否を返す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"名前が違う時"}}
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_model_fit_check_op")

    # {"責務":"model_gb が無い時 ValueError になることを確かめる","処理":["model_gb を抜いた params で run を呼ぶ","ValueError を期待する"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"アサーションで合否を返す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"ValueError が出ない時"}}
    def test_missing_model_gb_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"avail_gb": 8.0})

    # {"責務":"avail_gb が文字列の時 ValueError になることを確かめる","処理":["avail_gb を文字列にした params で run を呼ぶ","ValueError を期待する"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"アサーションで合否を返す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"ValueError が出ない時"}}
    def test_string_avail_gb_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"model_gb": 4.0, "avail_gb": "8.0"})

    # {"責務":"params が list の時 TypeError になることを確かめる","処理":["list を渡して run を呼ぶ","TypeError を期待する"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"アサーションで合否を返す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"TypeError が出ない時"}}
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([4.0, 8.0])


if __name__ == "__main__":
    unittest.main()
