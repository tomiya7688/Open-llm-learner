# wire_path_join_check の試験（unittest）。正常系（連結される・問題あり）、問題の種類（空・「..」・先頭の「/」・NUL）、問題の集約、必須キー欠落、型違い、params の型違い（list・None）、非 dict の結果の包み、neo 関数の呼び出し、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_path_join_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い時に区切りを / で結んだ path が返ることを確かめる","空の要素・「..」・先頭の「/」・NUL の各問題が ok False と problems に入ることを確かめる","問題が複数ある時に全部集まり、順序が保たれることを確かめる","空の list が問題になることを確かめる","必須キー（parts）が無い時に ValueError になることを確かめる","型が違う時（parts が list でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","neo 側の要素型違いが TypeError のまま伝わることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_path_join_check as wire


class TestWirePathJoinCheck(unittest.TestCase):
    # {"責務":"run の正常系・問題の種類・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 問題が無ければ区切りを「/」で結んだ path を返し、problems は空になる
    def test_run_joins_parts_when_ok(self):
        result = wire.run({"parts": ["data", "train", "a.txt"]})
        self.assertEqual(result, {"ok": True, "problems": [], "path": "data/train/a.txt"})

    # 正常系: 要素が一つだけでも問題が無ければそのまま path になる
    def test_run_single_part_is_path(self):
        result = wire.run({"parts": ["model"]})
        self.assertEqual(result, {"ok": True, "problems": [], "path": "model"})

    # 問題: 空文字の要素は ok False になり、path は空文字になる
    def test_run_empty_string_part_is_problem(self):
        result = wire.run({"parts": ["a", "", "b"]})
        self.assertFalse(result["ok"])
        self.assertEqual(result["path"], "")
        self.assertEqual(result["problems"], ["1 番目の要素が空です"])

    # 問題: 「..」を含む要素は部分一致で拒否する（「a..b」も含む）
    def test_run_dotdot_part_is_problem(self):
        result = wire.run({"parts": ["a", "..", "b"]})
        self.assertFalse(result["ok"])
        self.assertIn("1 番目の要素に「..」が含まれています", result["problems"])
        result_partial = wire.run({"parts": ["a..b"]})
        self.assertFalse(result_partial["ok"])

    # 問題: 先頭が「/」の要素は絶対パスになるため拒否する
    def test_run_leading_slash_part_is_problem(self):
        result = wire.run({"parts": ["a", "/etc"]})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["1 番目の要素が「/」で始まっています"])

    # 問題: NUL 文字を含む要素は拒否する
    def test_run_nul_char_part_is_problem(self):
        result = wire.run({"parts": ["a\x00b"]})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["0 番目の要素に NUL 文字が含まれています"])

    # 問題: 空の list は要素が空という問題になる
    def test_run_empty_list_is_problem(self):
        result = wire.run({"parts": []})
        self.assertEqual(result, {"ok": False, "problems": ["要素が空です"], "path": ""})

    # 集約: 問題は途中で止めず、見つけたものを順序通りすべて集める
    def test_run_collects_all_problems_in_order(self):
        result = wire.run({"parts": ["", "..", "/x", "a\x00"]})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            [
                "0 番目の要素が空です",
                "1 番目の要素に「..」が含まれています",
                "2 番目の要素が「/」で始まっています",
                "3 番目の要素に NUL 文字が含まれています",
            ],
        )
        self.assertEqual(result["path"], "")

    # 必須キー（parts）が無い時は ValueError にする
    def test_run_missing_parts_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["a"]})

    # 省略: params を省略すると空の dict とみなされ、parts が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（parts が list でない）は ValueError にする
    def test_run_non_list_parts_raises_value_error(self):
        for bad in ("a/b", ("a", "b"), 3, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"parts": bad})

    # params が list の時は dict ではないので TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"parts": ["a"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 要素の型違いは neo 側の TypeError がそのまま伝わる
    def test_run_non_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run({"parts": ["a", 1]})

    # 余分なキーは無視され、parts だけで結果が決まる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"parts": ["a", "b"], "extra": 1})
        self.assertEqual(result["path"], "a/b")

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda parts: "joined"):
            out = wire.run({"parts": ["a"]})
        self.assertEqual(out, {"result": "joined"})

    # run は neo 関数を parts のキーワード引数で一度呼ぶ
    def test_run_calls_target_with_parts(self):
        # 型ヒントを読むため、MagicMock ではなく同じ引数の実関数で呼び出しを記録する
        calls = []

        def recording(parts: list) -> dict:
            calls.append(parts)
            return {"ok": True}

        with mock.patch.object(wire, "_TARGET", recording):
            out = wire.run({"parts": ["x", "y"]})
        self.assertEqual(calls, [["x", "y"]])
        self.assertEqual(out, {"ok": True})

    # run は params を変更しない（中身の list も含めて比べる）
    def test_run_does_not_modify_params(self):
        params = {"parts": ["a", "", "..", "b"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_path_join_check_op")


if __name__ == "__main__":
    unittest.main()
