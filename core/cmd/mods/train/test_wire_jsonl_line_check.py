# wire_jsonl_line_check の試験（unittest）。正常系（オブジェクト・改行・解析失敗・配列）、境界（空文字・キーの並び）、必須キー欠落、型違い（line が str でない）、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_jsonl_line_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["1 行が単一の JSON オブジェクトの時に ok が True になることを確かめる","改行を含む時に問題として記録されることを確かめる","解析できない時に keys が空になることを確かめる","配列や数値の時に dict でない問題になることを確かめる","空文字が解析できない問題になることを確かめる","keys がソートされて返ることを確かめる","必須キー（line）が無い時に ValueError になることを確かめる","型が違う時（line が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_jsonl_line_check as wire


class TestWireJsonlLineCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 単一の JSON オブジェクトの 1 行は問題なしで、キーがソートされて返る
    def test_run_ok_object_line_returns_sorted_keys(self):
        result = wire.run({"line": '{"b": 1, "a": 2}'})
        self.assertEqual(result, {"ok": True, "problems": [], "keys": ["a", "b"]})

    # 正常系: キーが無い空のオブジェクトは問題なしで、keys は空の一覧
    def test_run_empty_object_is_ok(self):
        result = wire.run({"line": "{}"})
        self.assertEqual(result, {"ok": True, "problems": [], "keys": []})

    # 範囲外: 改行を含む行は改行の問題として記録され、ok は False
    def test_run_newline_in_line_is_recorded(self):
        result = wire.run({"line": '{"a": 1}\n'})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("改行", result["problems"][0])
        self.assertEqual(result["keys"], ["a"])

    # 範囲外: キャリッジリターンを含む行も改行の問題になる
    def test_run_carriage_return_is_recorded(self):
        result = wire.run({"line": '{"a": 1}\r'})
        self.assertFalse(result["ok"])
        self.assertIn("改行", result["problems"][0])

    # 範囲外: JSON として解析できない行は問題として記録され、keys は空になる
    def test_run_unparseable_line_returns_empty_keys(self):
        result = wire.run({"line": "{not json"})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["JSON として解析できません"], "keys": []},
        )

    # 境界: 空文字は解析できない行として扱われる
    def test_run_empty_string_is_unparseable(self):
        result = wire.run({"line": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["keys"], [])
        self.assertIn("JSON として解析できません", result["problems"])

    # 範囲外: JSON として正しい配列は dict でないという問題になる
    def test_run_array_line_is_not_object(self):
        result = wire.run({"line": "[1, 2]"})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["オブジェクト（dict）ではありません"], "keys": []},
        )

    # 範囲外: 数値や文字列の JSON も dict ではないという問題になる
    def test_run_scalar_json_is_not_object(self):
        for bad in ("1", '"text"', "null", "true"):
            with self.subTest(bad=bad):
                result = wire.run({"line": bad})
                self.assertFalse(result["ok"])
                self.assertIn("オブジェクト（dict）ではありません", result["problems"])

    # 境界: 改行を含み、かつ配列の行は両方の問題が順に記録される
    def test_run_newline_and_array_records_both_problems(self):
        result = wire.run({"line": "[1]\n"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertIn("改行", result["problems"][0])
        self.assertIn("オブジェクト（dict）ではありません", result["problems"][1])

    # 必須キー（line）が無い時は ValueError にする
    def test_run_missing_line_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "{}"})

    # 省略: params を省略すると空の dict とみなされ、line が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（line が str でない）は ValueError にする
    def test_run_non_str_line_raises_value_error(self):
        for bad in (None, b'{"a": 1}', 1, ["a"], {"a": 1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"line": bad})

    # 型が違う時（bool は int の型違い）でも ValueError にする（line の確認で通る値ではない）
    def test_run_bool_line_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"line": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(['{"a": 1}'])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda line: [line]):
            out = wire.run({"line": "x"})
        self.assertEqual(out, {"result": ["x"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"line": "[1]\n"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_jsonl_line_check_op")


if __name__ == "__main__":
    unittest.main()
