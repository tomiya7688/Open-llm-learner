# wire_data_file_kind_check の試験（unittest）。正常系（四つの形式）、範囲外（未知の形式・空文字・大文字）、問題の内容、必須キー欠落、型違い（str 以外・bool）、params の型違い、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_file_kind_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["txt・md・jsonl・csv の時に ok が True で problems が空になることを確かめる","未知の形式・空文字・大文字の時に ok が False になることを確かめる","必須キー（kind）が無い時に ValueError になることを確かめる","kind が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると kind が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_file_kind_check as wire


class TestWireDataFileKindCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可された形式（txt・md・jsonl・csv）は ok が True で problems が空になる
    def test_run_accepts_each_known_kind(self):
        for kind in ("txt", "md", "jsonl", "csv"):
            with self.subTest(kind=kind):
                result = wire.run({"kind": kind})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未知の形式（xlsx）は ok が False で、問題の説明が一件入る
    def test_run_rejects_unknown_kind(self):
        result = wire.run({"kind": "xlsx"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 空文字は未知の形式として ok が False になる
    def test_run_rejects_empty_string(self):
        result = wire.run({"kind": ""})
        self.assertFalse(result["ok"])

    # 範囲外: 大文字の形式（CSV）は別の記号として扱い、ok が False になる
    def test_run_is_case_sensitive(self):
        result = wire.run({"kind": "CSV"})
        self.assertFalse(result["ok"])

    # 境界: 余分なキーがあっても kind だけを読み、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"kind": "md", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 必須キー（kind）が無い時は ValueError にする
    def test_run_missing_kind_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "csv"})

    # 省略: params を省略すると空の dict とみなされ、kind が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str 以外）は ValueError にする
    def test_run_non_str_kind_raises_value_error(self):
        for bad in (1, 1.5, None, ["csv"], ("csv",)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"kind": bad})

    # 型が違う時（bool）は str でないので ValueError にする
    def test_run_bool_kind_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"kind": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["csv"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda kind: True):
            out = wire.run({"kind": "csv"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"kind": "xlsx"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_file_kind_check_op")


if __name__ == "__main__":
    unittest.main()
