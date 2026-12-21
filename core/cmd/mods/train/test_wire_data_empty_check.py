# wire_data_empty_check の試験（unittest）。正常系（空の行なし・あり）、範囲外（負の値）、必須キー欠落、型違い（文字列・小数・None・bool）、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_empty_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["空の行が 0 の時に ok が True で problems が空になることを確かめる","空の行が 1 以上の時に ok が False になり問題が一件になることを確かめる","0 と 1 の境界の結果を確かめる","負の値は neo 側の ValueError になることを確かめる","必須キー（empty_count）が無い時に ValueError になることを確かめる","型が違う時（文字列・小数・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると empty_count が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_empty_check as wire


class TestWireDataEmptyCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空の行が 0 なら ok が True で problems が空の dict を返す
    def test_run_zero_empty_rows_is_ok(self):
        result = wire.run({"empty_count": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 空の行が 1 つあれば ok が False で問題が一件になる
    def test_run_one_empty_row_is_problem(self):
        result = wire.run({"empty_count": 1})
        self.assertEqual(result, {"ok": False, "problems": ["空の行がある"]})

    # 境界: 空の行が多数（100）でも問題は一件にまとめられる
    def test_run_many_empty_rows_still_one_problem(self):
        result = wire.run({"empty_count": 100})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["空の行がある"])

    # 範囲外: 空の行数が負の値なら neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"empty_count": -1})

    # 必須キー（empty_count）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("1", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"empty_count": bad})

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"empty_count": bad})

    # params が省略された時は空の dict とみなされ、empty_count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"empty_count": 0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda empty_count: True):
            out = wire.run({"empty_count": 0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"empty_count": 2}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_empty_check_op")


if __name__ == "__main__":
    unittest.main()
