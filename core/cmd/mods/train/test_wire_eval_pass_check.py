# wire_eval_pass_check の試験（unittest）。正常系、必須項目の欠落、型の誤り、params の形を確かめる。
# {"責務":{"module":"wire_eval_pass_check.run の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["合格のスコアで dict が返ることを確かめる","score が無い時に ValueError になることを確かめる","threshold が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_eval_pass_check as wire


class TestWireEvalPassCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: score=0.9, threshold=0.8 のとき戻り値は dict で、合格になる
    def test_run_returns_dict_for_passing_score(self):
        result = wire.run({"score": 0.9, "threshold": 0.8})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 異常系: score が無い時は ValueError にする
    def test_run_raises_value_error_when_score_missing(self):
        with self.assertRaises(ValueError):
            wire.run({"threshold": 0.8})

    # 異常系: threshold が文字列の時は ValueError にする
    def test_run_raises_value_error_when_threshold_is_string(self):
        with self.assertRaises(ValueError):
            wire.run({"score": 0.9, "threshold": "0.8"})

    # 異常系: params が list の時は TypeError にする
    def test_run_raises_type_error_when_params_is_list(self):
        with self.assertRaises(TypeError):
            wire.run([0.9, 0.8])


if __name__ == "__main__":
    unittest.main()
