# wire_context_fit_check の試験（unittest）。正常系、必須値の欠落と型の誤り、TypeError、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_context_fit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["戻り値が dict であることを確かめる","context_len の欠落で ValueError になることを確かめる","max_len が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_context_fit_check as wire


class TestWireContextFitCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: context_len=100, max_len=2048 で戻り値が dict になる
    def test_run_returns_dict(self):
        result = wire.run({"context_len": 100, "max_len": 2048})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])

    # context_len が無い時は ValueError にする
    def test_run_missing_context_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_len": 2048})

    # max_len が文字列の時は ValueError にする
    def test_run_string_max_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"context_len": 100, "max_len": "2048"})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([100, 2048])

    # OP_NAME の値を確かめる
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "utility_context_fit_check_op")


if __name__ == "__main__":
    unittest.main()
