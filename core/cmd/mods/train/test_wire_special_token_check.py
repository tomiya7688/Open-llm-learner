# wire_special_token_check の試験（unittest）。正常系（問題なし・問題あり）、境界（空の一覧・複数の問題・空文字と重複の同時）、必須キー欠落、型違い（tokens が list でない・要素が str でない・tuple）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_special_token_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い時に ok が True と空の problems になることを確かめる","空文字がある時に problems に理由が入ることを確かめる","重複がある時に problems に理由が入ることを確かめる","空文字と重複が同時の時に問題が二つ入ることを確かめる","空の一覧は問題なしになることを確かめる","必須キー（tokens）が無い時に ValueError になることを確かめる","tokens が list でない時（str・tuple）に ValueError になることを確かめる","要素が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_special_token_check as wire


class TestWireSpecialTokenCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空文字も重複も無ければ ok が True で problems は空の dict を返す
    def test_run_returns_ok_when_no_problem(self):
        result = wire.run({"tokens": ["<s>", "</s>"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の一覧は問題なしとして扱う
    def test_run_empty_list_is_ok(self):
        result = wire.run({"tokens": []})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空文字が含まれると「空文字の特殊記号がある」の問題が一件入る
    def test_run_reports_empty_token(self):
        result = wire.run({"tokens": ["<s>", ""]})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["空文字の特殊記号がある"])

    # 範囲外: 重複があると「特殊記号が重複している」の問題が一件入る
    def test_run_reports_duplicate_token(self):
        result = wire.run({"tokens": ["<s>", "<s>"]})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["特殊記号が重複している"])

    # 境界: 空文字と重複が同時にあれば問題が二つ、順序は空文字が先
    def test_run_reports_both_problems_in_order(self):
        result = wire.run({"tokens": ["", "", "a"]})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["空文字の特殊記号がある", "特殊記号が重複している"],
        )

    # 境界: 空文字が一つだけなら重複ではないので問題は一件
    def test_run_single_empty_token_is_one_problem(self):
        result = wire.run({"tokens": [""]})
        self.assertEqual(result["problems"], ["空文字の特殊記号がある"])

    # 省略: params を省略すると空の dict とみなされ、tokens が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（tokens）が無い時は ValueError にする
    def test_run_missing_tokens_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["a"]})

    # 型が違う時（tokens が list でない）は ValueError にする
    def test_run_non_list_tokens_raises_value_error(self):
        for bad in ("<s>", 1, None, ("a", "b")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"tokens": bad})

    # 型が違う時（要素が str でない）は ValueError にする
    def test_run_non_str_element_raises_value_error(self):
        for bad in ([1], ["a", None], ["a", ["b"]]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"tokens": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"tokens": ["a"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda tokens: ["一覧"]):
            out = wire.run({"tokens": ["a"]})
        self.assertEqual(out, {"result": ["一覧"]})

    # run は params を変更しない（tokens の中身も変えない）
    def test_run_does_not_modify_params(self):
        params = {"tokens": ["", "a", "a"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_special_token_check_op")


if __name__ == "__main__":
    unittest.main()
