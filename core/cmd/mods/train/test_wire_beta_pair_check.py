# 2 件のベータの組を判定する操作（wire_beta_pair_check）の試験。
# {"責務":"正常な値の結果、キー無し・型違いの ValueError、params が list の TypeError を確かめる","処理":["正常な値で dict の結果が返ることを確かめる","キー無しで ValueError","文字列の値で ValueError","params が list で TypeError","params が変更されないことを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"unittest のテストケースを提供する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
import unittest

from wire_beta_pair_check import OP_NAME, run


# {"責務":"操作 run の入出力の規格を確かめるテストケース","処理":["各テストで run を呼び、戻り値や例外を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"テストの結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
class WireBetaPairCheckTest(unittest.TestCase):

    # 正常な値では dict の結果が返り、ok と problems を持つことを確かめる
    def test_valid_values_return_result(self):
        result = run({"betas": [0.9, 0.999]})
        self.assertIsInstance(result, dict)
        self.assertIn("ok", result)
        self.assertIn("problems", result)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 操作名が規定の文字列であることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_beta_pair_check_op")

    # betas キーが無い時は ValueError になることを確かめる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # 型違い（文字列）は ValueError になることを確かめる
    def test_wrong_type_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"betas": "0.9,0.999"})

    # params が list の時は TypeError になることを確かめる
    def test_params_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([0.9, 0.999])

    # params の dict と中の list が変更されないことを確かめる
    def test_params_not_mutated(self):
        betas = [0.9, 0.999]
        params = {"betas": betas}
        run(params)
        self.assertEqual(params, {"betas": [0.9, 0.999]})
        self.assertIs(params["betas"], betas)


if __name__ == "__main__":
    unittest.main()
