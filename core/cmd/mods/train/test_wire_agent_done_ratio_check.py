# wire_agent_done_ratio_check の試験（unittest）。正常系、必須項目の欠落、型の誤り、params の型の誤りを確かめる。
# {"責務":{"module":"wire_agent_done_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["done=3, total=10 で期待の dict になることを確かめる","done が無い時に ValueError になることを確かめる","total が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_done_ratio_check as wire


class TestWireAgentDoneRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: done=3, total=10 は ok の dict になる
    def test_run_returns_dict_for_valid_params(self):
        result = wire.run({"done": 3, "total": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # done が無い時は ValueError にする
    def test_run_missing_done_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total": 10})

    # total が文字列の時は ValueError にする
    def test_run_total_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"done": 3, "total": "10"})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1, 2])

    # OP_NAME の値を確かめる
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_done_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
