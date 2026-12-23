# wire_storage_free_check の試験（unittest）。正常系（空きが十分・同量・整数と小数）、範囲外（不足）、必須キー欠落、型違い（bool・文字列・None）、負・NaN・無限大、params の型違い（list・None）、dict と非 dict の結果の扱い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_storage_free_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["空きが必要量以上の時に True が result に包まれることを確かめる","空きが不足する時に False が result に包まれることを確かめる","同量の時に True になることを確かめる","整数と小数の両方を受け付けることを確かめる","必須キー（free・need）が無い時に ValueError になることを確かめる","bool・文字列・None を渡した時に ValueError になることを確かめる","負・NaN・無限大を neo 側の ValueError で拒否することを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict の時はそのまま返し、dict でない時は {\"result\": 値} に包むことを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_storage_free_check as wire


class TestWireStorageFreeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空きが必要量より多い時は True を result に包んで返す
    def test_run_returns_true_when_enough_space(self):
        self.assertEqual(wire.run({"free": 10, "need": 5}), {"result": True})

    # 範囲外: 空きが必要量より少ない時は False を result に包んで返す
    def test_run_returns_false_when_not_enough_space(self):
        self.assertEqual(wire.run({"free": 3, "need": 5}), {"result": False})

    # 境界: 空きと必要量が同じなら True になる
    def test_run_equal_amounts_returns_true(self):
        self.assertEqual(wire.run({"free": 5, "need": 5}), {"result": True})

    # 境界: 0 同士の比較も True になる
    def test_run_zero_amounts_returns_true(self):
        self.assertEqual(wire.run({"free": 0, "need": 0}), {"result": True})

    # 正常系: 小数の値も受け付け、判定できる
    def test_run_accepts_float_values(self):
        self.assertEqual(wire.run({"free": 2.5, "need": 2.25}), {"result": True})
        self.assertEqual(wire.run({"free": 2.0, "need": 2.5}), {"result": False})

    # 省略: params を省略すると空の dict とみなされ、free が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（free）が無い時は ValueError にする
    def test_run_missing_free_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"need": 5})

    # 必須キー（need）が無い時は ValueError にする
    def test_run_missing_need_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"free": 5})

    # 型違い: bool は数値として扱わず、free と need のどちらでも ValueError にする
    def test_run_bool_values_raise_value_error(self):
        for params in ({"free": True, "need": 1}, {"free": 1, "need": False}):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型違い: 文字列や None は ValueError にする
    def test_run_non_numeric_values_raise_value_error(self):
        for bad in ("5", None, [5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"free": bad, "need": 1})

    # 範囲外: 負の値は neo 側の ValueError で拒否する
    def test_run_negative_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"free": -1, "need": 1})
        with self.assertRaises(ValueError):
            wire.run({"free": 1, "need": -1})

    # 範囲外: NaN と無限大は neo 側の ValueError で拒否する
    def test_run_non_finite_values_raise_value_error(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"free": bad, "need": 1})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"free": 1, "need": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda free, need: "判定"):
            out = wire.run({"free": 1, "need": 1})
        self.assertEqual(out, {"result": "判定"})

    # 戻り値が dict の時はそのまま返す（二重に包まない）
    def test_run_returns_dict_result_as_is(self):
        with mock.patch.object(wire, "_TARGET", lambda free, need: {"ok": True}):
            out = wire.run({"free": 1, "need": 1})
        self.assertEqual(out, {"ok": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"free": 3, "need": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_storage_free_check_op")


if __name__ == "__main__":
    unittest.main()
