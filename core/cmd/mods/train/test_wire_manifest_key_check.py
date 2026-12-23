# wire_manifest_key_check の試験（unittest）。正常系（必須キーが揃う・不足する）、不足の並び順と重複、空の必須キー、params の省略・型違い、必須引数の欠落、引数の型違い、required_keys の要素の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_manifest_key_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["必須キーが全て揃う時に ok が True で missing が空になることを確かめる","必須キーが不足する時に missing が昇順で並ぶことを確かめる","必須キーの重複が 1 件にまとまることを確かめる","必須キーが空の一覧の時に ok が True になることを確かめる","params を省略した時と None・list の時の扱いを確かめる","必須引数（required_keys・manifest）が無い時に ValueError になることを確かめる","型が違う時（required_keys が list でない、manifest が dict でない）に ValueError になることを確かめる","required_keys の要素が str でない時に ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_manifest_key_check as wire


class TestWireManifestKeyCheck(unittest.TestCase):
    # {"責務":"run の正常系・不足・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 必須キーが全てマニフェストにあれば ok が True で missing が空になる
    def test_run_ok_when_all_keys_present(self):
        result = wire.run({"required_keys": ["a", "b"], "manifest": {"a": 1, "b": 2}})
        self.assertEqual(result, {"ok": True, "missing": []})

    # 不足: 必須キーが一つ無ければ ok が False で、その名前が missing に入る
    def test_run_reports_one_missing_key(self):
        result = wire.run({"required_keys": ["a", "b"], "manifest": {"a": 1}})
        self.assertEqual(result, {"ok": False, "missing": ["b"]})

    # 不足: 複数の不足は昇順に並ぶ（入力の順に依らない）
    def test_run_missing_keys_are_sorted(self):
        result = wire.run({"required_keys": ["z", "m", "a"], "manifest": {}})
        self.assertEqual(result, {"ok": False, "missing": ["a", "m", "z"]})

    # 境界: 必須キーの重複は 1 件として扱われる
    def test_run_duplicated_required_key_counted_once(self):
        result = wire.run({"required_keys": ["a", "a", "b"], "manifest": {"a": 1}})
        self.assertEqual(result, {"ok": False, "missing": ["b"]})

    # 境界: 必須キーが空の一覧なら、マニフェストの中身に関係なく ok が True になる
    def test_run_empty_required_keys_is_ok(self):
        result = wire.run({"required_keys": [], "manifest": {}})
        self.assertEqual(result, {"ok": True, "missing": []})

    # 境界: マニフェストに余分なキーがあっても、必須キーが揃っていれば ok が True になる
    def test_run_extra_manifest_keys_are_ignored(self):
        result = wire.run({"required_keys": ["a"], "manifest": {"a": 1, "x": 2}})
        self.assertEqual(result, {"ok": True, "missing": []})

    # 省略: params を省略すると空の dict とみなされ、必須引数が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が None の時は dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([["a"], {"a": 1}])

    # 必須キー（required_keys）が無い時は ValueError にする
    def test_run_missing_required_keys_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"manifest": {"a": 1}})

    # 必須キー（manifest）が無い時は ValueError にする
    def test_run_missing_manifest_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"required_keys": ["a"]})

    # 型が違う時（required_keys が list でない）は ValueError にする
    def test_run_non_list_required_keys_raises_value_error(self):
        for bad in ("ab", ("a",), {"a"}, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"required_keys": bad, "manifest": {}})

    # 型が違う時（manifest が dict でない）は ValueError にする
    def test_run_non_dict_manifest_raises_value_error(self):
        for bad in (["a"], "a", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"required_keys": ["a"], "manifest": bad})

    # 型が違う時（required_keys に str 以外の要素がある）は ValueError にする
    def test_run_non_str_key_element_raises_value_error(self):
        for bad in (1, None, ["x"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"required_keys": ["a", bad], "manifest": {}})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda required_keys, manifest: ["a"]):
            out = wire.run({"required_keys": ["a"], "manifest": {}})
        self.assertEqual(out, {"result": ["a"]})

    # run は params を変更しない（入れ子の list や dict も含めて）
    def test_run_does_not_modify_params(self):
        params = {"required_keys": ["b", "a"], "manifest": {"a": 1}}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_manifest_key_check_op")


if __name__ == "__main__":
    unittest.main()
