# wire_eval_gate の試験（unittest）。正常系、必須の引数の欠落、型の誤り、params の型と不変、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_gate.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["判定結果が dict で返ることを確かめる","diff の欠落で ValueError になることを確かめる","pooled_stdev が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","params の中身が呼び出し後も変わらないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_eval_gate as wire


class TestWireEvalGate(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: diff と pooled_stdev を与えると dict が返る
    def test_run_returns_dict(self):
        result = wire.run({"diff": 0.5, "pooled_stdev": 1.0})
        self.assertIsInstance(result, dict)
        self.assertEqual(result["verdict"], "保留")

    # 正常系: judge の結果と同じ内容になる
    def test_run_matches_judge(self):
        from neo_eval_gate import judge
        self.assertEqual(wire.run({"diff": 3.0, "pooled_stdev": 1.0}), judge(3.0, 1.0))

    # diff が無い時は ValueError にする
    def test_run_missing_diff_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"pooled_stdev": 1.0})

    # pooled_stdev が文字列の時は ValueError にする
    def test_run_string_pooled_stdev_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"diff": 0.5, "pooled_stdev": "1.0"})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5, 1.0])

    # 渡した params は呼び出し後も変わらない
    def test_run_does_not_mutate_params(self):
        params = {"diff": 0.5, "pooled_stdev": 1.0, "extra": [1, 2]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_gate_op")


if __name__ == "__main__":
    unittest.main()
