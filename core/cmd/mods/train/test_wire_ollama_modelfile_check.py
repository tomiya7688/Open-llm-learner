# wire_ollama_modelfile_check の試験（unittest）。正常系（FROM がちょうど 1 つ）、範囲外（FROM が無い・2 つ以上）、境界（大文字小文字・空白行）、必須キー欠落、型違い（lines が list でない・要素が str でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_ollama_modelfile_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["FROM の行がちょうど 1 つの時に ok が True になることを確かめる","FROM の行が無い時に ok が False と理由の一覧になることを確かめる","FROM の行が 2 つ以上の時に ok が False と理由の一覧になることを確かめる","命令の大文字小文字を区別しないことを確かめる","空白だけの行を無視することを確かめる","必須キー（lines）が無い時に ValueError になることを確かめる","型が違う時（lines が list でない、要素が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_ollama_modelfile_check as wire


class TestWireOllamaModelfileCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: FROM の行がちょうど 1 つなら ok が True で problems は空
    def test_run_ok_with_single_from(self):
        result = wire.run({"lines": ["FROM llama3", "PARAMETER temperature 0.7"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: FROM の行が無ければ ok が False で理由を一件返す
    def test_run_no_from_reports_problem(self):
        result = wire.run({"lines": ["PARAMETER temperature 0.7"]})
        self.assertEqual(result, {"ok": False, "problems": ["FROM の行が無い"]})

    # 範囲外: 空の一覧も FROM が無いので ok が False になる
    def test_run_empty_list_reports_no_from(self):
        result = wire.run({"lines": []})
        self.assertEqual(result, {"ok": False, "problems": ["FROM の行が無い"]})

    # 範囲外: FROM の行が 2 つ以上あれば ok が False で理由を返す
    def test_run_two_from_reports_problem(self):
        result = wire.run({"lines": ["FROM a", "FROM b"]})
        self.assertEqual(result, {"ok": False, "problems": ["FROM の行が 2 つ以上ある"]})

    # 境界: 命令は大文字小文字を区別しないので、小文字の from も FROM として数える
    def test_run_lowercase_from_counts_as_from(self):
        result = wire.run({"lines": ["from llama3"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空白だけの行は語が無いので FROM として数えない
    def test_run_blank_lines_are_ignored(self):
        result = wire.run({"lines": ["   ", "", "FROM llama3"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: FROM が語の先頭でない行（コメント中の FROM など）は数えない
    def test_run_from_not_at_start_is_not_counted(self):
        result = wire.run({"lines": ["# FROM を書く", "FROM llama3"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、lines が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（lines）が無い時は ValueError にする
    def test_run_missing_lines_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["FROM a"]})

    # 型が違う時（lines が list でない）は ValueError にする
    def test_run_non_list_lines_raises_value_error(self):
        for bad in ("FROM a", ("FROM a",), None, 1):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"lines": bad})

    # 型が違う時（要素が str でない）は neo 側の TypeError を ValueError に読み替える
    def test_run_non_str_element_raises_value_error(self):
        for bad in ([1], ["FROM a", None], [b"FROM a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"lines": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"lines": ["FROM a"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda lines: ["x"]):
            out = wire.run({"lines": ["FROM a"]})
        self.assertEqual(out, {"result": ["x"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"lines": ["FROM a", "FROM b"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_ollama_modelfile_check_op")


if __name__ == "__main__":
    unittest.main()
