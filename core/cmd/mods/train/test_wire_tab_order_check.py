# wire_tab_order_check の試験（unittest）。正常系（重複なし・重複あり・余分なキー）、境界（空の order・重複が複数）、必須キー欠落、型違い（list でない・要素が str でない・bool の要素）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_tab_order_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["重複が無い order で ok が True と problems の空一覧になることを確かめる","重複がある order で「タブ順の重複」一件の problems になることを確かめる","重複が複数あっても problems は一件のままになることを確かめる","余分なキーは無視されることを確かめる","空の order は neo 側の ValueError になることを確かめる","order が無い時、省略された時に ValueError になることを確かめる","order が list でない時に ValueError になることを確かめる","要素が str でない時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_tab_order_check as wire


class TestWireTabOrderCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 重複が無ければ ok が True で problems は空の一覧になる
    def test_run_ok_when_no_duplicates(self):
        result = wire.run({"order": ["home", "chat", "settings"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 重複があれば ok が False で「タブ順の重複」の一件が入る
    def test_run_reports_duplicate(self):
        result = wire.run({"order": ["home", "chat", "home"]})
        self.assertEqual(result, {"ok": False, "problems": ["タブ順の重複"]})

    # 境界: 重複が複数あっても problems は一件のままになる（neo 側の仕様どおり）
    def test_run_multiple_duplicates_still_one_problem(self):
        result = wire.run({"order": ["a", "a", "b", "b"]})
        self.assertEqual(result, {"ok": False, "problems": ["タブ順の重複"]})

    # 境界: 要素が一つだけの order は重複が無いので ok が True になる
    def test_run_single_element_is_ok(self):
        result = wire.run({"order": ["only"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 余分なキーは無視され、order だけで判定する
    def test_run_ignores_extra_keys(self):
        result = wire.run({"order": ["a", "b"], "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空の order は neo 側の ValueError がそのまま出る
    def test_run_empty_order_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"order": []})

    # 必須キー（order）が無い時は ValueError にする
    def test_run_missing_order_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["a"]})

    # 省略: params を省略すると空の dict とみなされ、order が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（order が list でない）は ValueError にする
    def test_run_non_list_order_raises_value_error(self):
        for bad in ("a,b", ("a", "b"), None, True, 3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"order": bad})

    # 型が違う時（要素が str でない）は ValueError にする。bool も str ではないので含める
    def test_run_non_str_element_raises_value_error(self):
        for bad in ([1, 2], ["a", None], ["a", True], [b"a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"order": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"order": ["a"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda order: ["x"]):
            out = wire.run({"order": ["a"]})
        self.assertEqual(out, {"result": ["x"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"order": ["a", "a", "b"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_tab_order_check_op")


if __name__ == "__main__":
    unittest.main()
