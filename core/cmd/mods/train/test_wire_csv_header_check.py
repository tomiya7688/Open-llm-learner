# wire_csv_header_check の試験（unittest）。正常系（重複なし・重複あり）、境界（単一列・大文字小文字の区別）、必須キー欠落、型違い（headers が list でない・要素が str でない・bool）、空の list、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_csv_header_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["列名に重複が無い時に ok が True で problems が空になることを確かめる","重複がある時に ok が False で問題が一件になることを確かめる","単一列と大文字小文字違いが重複にならないことを確かめる","headers が無い時に ValueError になることを確かめる","headers が list でない時と要素が str でない時に ValueError になることを確かめる","空の list の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_csv_header_check as wire


class TestWireCsvHeaderCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 列名に重複が無ければ ok が True で problems が空の dict を返す
    def test_run_ok_when_no_duplicates(self):
        result = wire.run({"headers": ["id", "name", "age"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 列名に重複があれば ok が False で「重複した列名」の一件を返す
    def test_run_reports_duplicate_headers(self):
        result = wire.run({"headers": ["id", "name", "id"]})
        self.assertEqual(result, {"ok": False, "problems": ["重複した列名"]})

    # 境界: 列が一つだけなら重複は無く ok が True になる
    def test_run_single_header_is_ok(self):
        result = wire.run({"headers": ["id"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 大文字と小文字の違いは別の列名として扱い、重複にしない
    def test_run_case_difference_is_not_duplicate(self):
        result = wire.run({"headers": ["Name", "name"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 同じ列名が三つ以上あっても、重複の問題は一件にまとめられる
    def test_run_many_duplicates_report_one_problem(self):
        result = wire.run({"headers": ["a", "a", "a"]})
        self.assertEqual(result, {"ok": False, "problems": ["重複した列名"]})

    # 省略: params を省略すると空の dict とみなされ、headers が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（headers）が無い時は ValueError にする
    def test_run_missing_headers_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["id"]})

    # 型違い: headers が list でない時は ValueError にする
    def test_run_non_list_headers_raises_value_error(self):
        for bad in ("id,name", ("id", "name"), None, 3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"headers": bad})

    # 型違い: 要素が str でない時は ValueError にする（neo 側の TypeError を揃える）
    def test_run_non_str_items_raise_value_error(self):
        for bad in ([1, 2], ["id", None], ["id", ["x"]]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"headers": bad})

    # 型違い: bool は list の型違いとして ValueError にする
    def test_run_bool_headers_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"headers": bad})

    # 境界: 空の list は neo 側で ValueError になる
    def test_run_empty_headers_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"headers": []})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"headers": ["id"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda headers: True):
            out = wire.run({"headers": ["id"]})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（重複のある入力でも、元の dict と list が変わらない）
    def test_run_does_not_modify_params(self):
        params = {"headers": ["id", "id"], "extra": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_csv_header_check_op")


if __name__ == "__main__":
    unittest.main()
