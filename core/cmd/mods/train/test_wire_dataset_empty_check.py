# wire_dataset_empty_check の試験（unittest）。正常系（行数 1 以上・0 行）、境界（行数 1 と 0）、範囲外（負の行数）、必須キー欠落、型違い（bool・文字列・float・None）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_dataset_empty_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["行数が 1 以上の時に ok が True で問題が空になることを確かめる","行数が 0 の時に「データが空」の問題になることを確かめる","行数が負の時に neo 側の ValueError になることを確かめる","必須キー（line_count）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・float・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_dataset_empty_check as wire


class TestWireDatasetEmptyCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 行数が多い時は ok が True で問題が空の dict を返す
    def test_run_ok_when_many_lines(self):
        result = wire.run({"line_count": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 行数が 1 なら空ではないので ok が True になる
    def test_run_boundary_one_line_is_ok(self):
        result = wire.run({"line_count": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 行数が 0 なら「データが空」の問題を持つ ok が False になる
    def test_run_zero_lines_reports_empty(self):
        result = wire.run({"line_count": 0})
        self.assertEqual(result, {"ok": False, "problems": ["データが空"]})

    # 範囲外: 行数が負なら neo 側の ValueError がそのまま出る
    def test_run_negative_lines_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"line_count": -1})

    # 省略: params を省略すると空の dict とみなされ、line_count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（line_count）が無い時は ValueError にする
    def test_run_missing_line_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 3})

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_line_count_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"line_count": bad})

    # 型が違う時（文字列・float・None・list）は ValueError にする
    def test_run_non_int_line_count_raises_value_error(self):
        for bad in ("3", 1.0, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"line_count": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"line_count": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda line_count: [line_count]):
            out = wire.run({"line_count": 2})
        self.assertEqual(out, {"result": [2]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"line_count": 0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、line_count だけで判定される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"line_count": 5, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_dataset_empty_check_op")


if __name__ == "__main__":
    unittest.main()
