# wire_batch_size_check の試験（unittest）。正常系、必須項目の欠落、型の誤り、params の不変を確かめる。
# {"責務":{"module":"wire_batch_size_check.run を標準ライブラリの unittest で確かめる"},
#  "処理":["width=16 で dict が返ることを確かめる","width が無い時に ValueError になることを確かめる","width が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_batch_size_check as wire


class TestWireBatchSizeCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: width=16 で dict が返り、範囲内で 2 のべき乗なので ok になり注記は空
    def test_run_returns_dict_for_valid_params(self):
        result = wire.run({"width": 16})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": [], "note": ""})

    # 必須の width が無い時は ValueError にする
    def test_run_without_width_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # width が文字列の時は ValueError にする
    def test_run_with_string_width_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": "16"})

    # bool は int として扱わず ValueError にする
    def test_run_with_bool_width_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": True})

    # params が list の時は TypeError にする
    def test_run_with_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([16])

    # 省略時は空の dict として扱われ、width が無いので ValueError になる
    def test_run_without_argument_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 渡した params は呼び出し後も変わらない
    def test_run_does_not_mutate_params(self):
        params = {"width": 16}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_batch_size_check_op")


if __name__ == "__main__":
    unittest.main()
