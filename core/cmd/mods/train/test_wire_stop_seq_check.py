# wire_stop_seq_check の試験（unittest）。正常系（問題なし・問題あり・複数問題）、境界（空の一覧・空文字の要素）、必須キー欠落、型違い（stop_seqs が list でない・要素が str でない・bool の要素）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_stop_seq_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["停止文字列が問題なければ ok が True で problems が空になることを確かめる","停止文字列が空の一覧の時に problems に理由が入ることを確かめる","空文字の要素がある時に problems に理由が入ることを確かめる","必須キー（stop_seqs）が無い時に ValueError になることを確かめる","stop_seqs が list でない時に ValueError になることを確かめる","要素が str でない時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_stop_seq_check as wire


class TestWireStopSeqCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 停止文字列が問題なければ ok が True で problems が空になる
    def test_run_ok_when_stop_seqs_are_valid(self):
        result = wire.run({"stop_seqs": ["</s>", "\n\n"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 停止文字列が一つだけでも問題なし
    def test_run_ok_with_single_stop_seq(self):
        result = wire.run({"stop_seqs": ["END"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の一覧は「停止文字列が無い」という問題になる
    def test_run_empty_list_reports_missing_problem(self):
        result = wire.run({"stop_seqs": []})
        self.assertEqual(result, {"ok": False, "problems": ["停止文字列が無い"]})

    # 範囲外: 空文字の要素があれば「空の停止文字列がある」という問題になる
    def test_run_empty_string_element_reports_problem(self):
        result = wire.run({"stop_seqs": ["a", ""]})
        self.assertEqual(result, {"ok": False, "problems": ["空の停止文字列がある"]})

    # 境界: 空文字だけの一覧でも問題は一件だけ（空の一覧ではないため「無い」は出ない）
    def test_run_only_empty_string_gives_single_problem(self):
        result = wire.run({"stop_seqs": [""]})
        self.assertEqual(result, {"ok": False, "problems": ["空の停止文字列がある"]})

    # 範囲外: 空白だけの文字列は空文字ではないので問題にならない
    def test_run_whitespace_only_is_not_empty(self):
        result = wire.run({"stop_seqs": [" "]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、stop_seqs が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（stop_seqs）が無い時は ValueError にする
    def test_run_missing_stop_seqs_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["a"]})

    # 型が違う時（stop_seqs が list でない）は ValueError にする
    def test_run_non_list_stop_seqs_raises_value_error(self):
        for bad in ("a", 1, None, ("a",)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"stop_seqs": bad})

    # 型が違う時（要素が str でない）は ValueError にする
    def test_run_non_str_element_raises_value_error(self):
        for bad in (1, None, ["a"], 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"stop_seqs": ["ok", bad]})

    # 型が違う時（要素が bool）は str ではないので ValueError にする
    def test_run_bool_element_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"stop_seqs": [bad]})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"stop_seqs": ["a"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda stop_seqs: True):
            out = wire.run({"stop_seqs": ["a"]})
        self.assertEqual(out, {"result": True})

    # 範囲外: 関数が使わない余分なキーは無視され、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"stop_seqs": ["a"], "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"stop_seqs": ["", "a"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_stop_seq_check_op")


if __name__ == "__main__":
    unittest.main()
