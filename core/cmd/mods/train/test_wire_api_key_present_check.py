# API キーの設定有無を判定する操作（wire_api_key_present_check）の試験。
# {"責務":"run の正常系と異常系（型違い・params の型違い）を確かめる","処理":["文字列と None で結果が返ることを確かめる","型違いは ValueError、params が list は TypeError を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"unittest のテストケース"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
import unittest

from wire_api_key_present_check import OP_NAME, run


# {"責務":"wire_api_key_present_check.run の振る舞いを試験する","処理":["正常な値で結果を確かめる","異常な値で例外を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"テスト結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
class WireApiKeyPresentCheckTest(unittest.TestCase):
    # 操作の名前が規格どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_api_key_present_check_op")

    # 文字列の値（ダミーの短い文字列）で結果が返ることを確かめる
    def test_string_value_returns_result(self):
        result = run({"key": "dummy"})
        self.assertIsInstance(result, dict)
        self.assertIs(result["result"], True)

    # 空文字で結果が返り、未設定扱いになることを確かめる
    def test_empty_string_returns_false(self):
        result = run({"key": ""})
        self.assertIs(result["result"], False)

    # None で結果が返ることを確かめる
    def test_none_value_returns_result(self):
        result = run({"key": None})
        self.assertIsInstance(result, dict)
        self.assertIs(result["result"], False)

    # params を省略した時は空の dict として扱われ、key 無しで結果が返ることを確かめる
    def test_omitted_params_returns_result(self):
        result = run()
        self.assertIsInstance(result, dict)
        self.assertIs(result["result"], False)

    # params を変更しないことを確かめる
    def test_params_not_modified(self):
        params = {"key": "dummy"}
        run(params)
        self.assertEqual(params, {"key": "dummy"})

    # 型違い（数値）は ValueError になることを確かめる
    def test_wrong_type_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"key": 123})

    # 型違い（bool）は ValueError になることを確かめる
    def test_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"key": True})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])


if __name__ == "__main__":
    unittest.main()
