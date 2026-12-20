# wire_agent_cost_guard_check の試験（unittest）。正常系、必須項目の欠落、型の誤り、params の不変、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_agent_cost_guard_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["cost=0.5, limit=2.0 で dict の結果を確かめる","cost が無い時の ValueError を確かめる","limit が文字列の時の ValueError を確かめる","params が list の時の TypeError を確かめる","params の中身が呼び出し後も変わらないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_agent_cost_guard_check as wire


class TestWireAgentCostGuardCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: cost=0.5, limit=2.0 は上限以下なので ok になる dict を返す
    def test_run_returns_dict_for_valid_params(self):
        result = wire.run({"cost": 0.5, "limit": 2.0})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # 必須の cost が無い時は ValueError にする
    def test_run_without_cost_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 2.0})

    # limit が文字列の時は ValueError にする
    def test_run_with_string_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"cost": 0.5, "limit": "2.0"})

    # params が list の時は TypeError にする
    def test_run_with_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5, 2.0])

    # 渡した params は呼び出し後も変わらない
    def test_run_does_not_mutate_params(self):
        params = {"cost": 0.5, "limit": 2.0, "extra": [1, 2]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_cost_guard_check_op")


if __name__ == "__main__":
    unittest.main()
