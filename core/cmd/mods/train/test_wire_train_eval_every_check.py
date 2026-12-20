# wire_train_eval_every_check の試験（unittest）。正常系、every の欠落と型の誤り、params の型の誤りを確かめる。
# {"責務":{"module":"wire_train_eval_every_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["every=100 で戻り値が dict になることを確かめる","every が無い時に ValueError になることを確かめる","every が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_train_eval_every_check as wire


class TestWireTrainEvalEveryCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: every=100 の時、戻り値は dict になる
    def test_run_returns_dict_for_every_100(self):
        result = wire.run({"every": 100})
        self.assertIsInstance(result, dict)

    # every が無い時は ValueError にする
    def test_run_raises_value_error_when_every_missing(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # every が文字列の時は ValueError にする
    def test_run_raises_value_error_when_every_is_string(self):
        with self.assertRaises(ValueError):
            wire.run({"every": "100"})

    # params が list の時は TypeError にする
    def test_run_raises_type_error_when_params_is_list(self):
        with self.assertRaises(TypeError):
            wire.run([100])


if __name__ == "__main__":
    unittest.main()
