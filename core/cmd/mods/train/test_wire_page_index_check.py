# wire_page_index_check の試験（unittest）。正常系（範囲内）、範囲外（ok が False）、境界（index が 1 と total、total が 0）、必須キー欠落（index・total）、型違い（文字列・bool・float）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_page_index_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の index と total で ok が True になることを確かめる","index が 0 や total を超える時に ok が False と問題の一覧になることを確かめる","total が 0 の時に ok が False になることを確かめる","必須キー（index・total）が無い時に ValueError になることを確かめる","型が違う時（文字列・bool・float）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_page_index_check as wire


class TestWirePageIndexCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（index が total の中ほど）なら ok が True で問題は空になる
    def test_run_returns_ok_when_in_range(self):
        result = wire.run({"index": 3, "total": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: index が 1 で total と同じ時も範囲内として ok が True になる
    def test_run_boundary_index_equals_one_and_total(self):
        self.assertEqual(wire.run({"index": 1, "total": 1}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"index": 5, "total": 5}), {"ok": True, "problems": []})

    # 範囲外: index が 0 の時は ok が False になり、問題が一件出る
    def test_run_index_zero_is_out_of_range(self):
        result = wire.run({"index": 0, "total": 3})
        self.assertEqual(result, {"ok": False, "problems": ["ページ番号が範囲外"]})

    # 範囲外: index が total を超える時は ok が False になる
    def test_run_index_above_total_is_out_of_range(self):
        result = wire.run({"index": 4, "total": 3})
        self.assertEqual(result, {"ok": False, "problems": ["ページ番号が範囲外"]})

    # 境界: 総ページ数が 0 の時は index が 1 でも ok が False になる
    def test_run_total_zero_is_out_of_range(self):
        result = wire.run({"index": 1, "total": 0})
        self.assertEqual(result, {"ok": False, "problems": ["ページ番号が範囲外"]})

    # 範囲外: 負の index は ok が False になる
    def test_run_negative_index_is_out_of_range(self):
        result = wire.run({"index": -2, "total": 5})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、index が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（index）が無い時は ValueError にする
    def test_run_missing_index_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total": 3})

    # 必須キー（total）が無い時は ValueError にする
    def test_run_missing_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"index": 1})

    # 型が違う時（文字列・float）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in ("1", 1.5, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"index": bad, "total": 3})
                with self.assertRaises(ValueError):
                    wire.run({"index": 1, "total": bad})

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_run_bool_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"index": True, "total": 3})
        with self.assertRaises(ValueError):
            wire.run({"index": 1, "total": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1, 3])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda index, total: [index, total]):
            out = wire.run({"index": 2, "total": 4})
        self.assertEqual(out, {"result": [2, 4]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"index": 2, "total": 4}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_page_index_check_op")


if __name__ == "__main__":
    unittest.main()
