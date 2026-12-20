# wire_list_format_names の試験（unittest）。正常系、型の誤り、params の不変、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_list_format_names.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["戻り値が list_format_names() の結果と一致することを確かめる","dict でない入力で TypeError になることを確かめる","params の中身が呼び出し後も変わらないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_list_format_names as wire
from doc_tools import list_format_names


class TestWireListFormatNames(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 戻り値の names が list_format_names() の結果と一致する
    def test_run_returns_names_matching_list_format_names(self):
        result = wire.run({})
        self.assertEqual(result, {"names": list_format_names()})

    # 省略された時も、空の dict と同じ結果になる
    def test_run_accepts_omitted_params(self):
        self.assertEqual(wire.run(), {"names": list_format_names()})

    # dict でない入力（None・文字列・list）は TypeError にする
    def test_run_rejects_non_dict_params(self):
        for bad in (None, "x", ["a"], 1):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # 渡した params は呼び出し後も変わらない
    def test_run_does_not_mutate_params(self):
        params = {"k": [1, 2], "n": "v"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_list_format_names_op")


if __name__ == "__main__":
    unittest.main()
