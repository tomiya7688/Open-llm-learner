# wire_ram_free_check の試験（unittest）。正常系（ok・メモリ不足）、境界（空き＝必要量は ok）、int を float の枠に使えること、必須キー欠落、型違い（文字列・bool・None）、neo 側の値域エラー（負・有限でない値）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_ram_free_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["空き RAM が必要量以上なら \"ok\" を result に包んで返すことを確かめる","空き RAM が不足なら \"メモリ不足\" を返すことを確かめる","空き RAM と必要量が同じ値の時は ok になることを確かめる","int の値を float の枠に使えることを確かめる","必須キー（free_gb・need_gb）が無い時に ValueError になることを確かめる","型が違う時（文字列・bool・None）に ValueError になることを確かめる","負や有限でない値は neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_ram_free_check as wire


class TestWireRamFreeCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空き RAM が必要量より多ければ「ok」を含む result を返す
    def test_run_returns_ok_when_enough_memory(self):
        result = wire.run({"free_gb": 16.0, "need_gb": 8.0})
        self.assertEqual(result, {"result": "ok"})

    # 正常系: 空き RAM が必要量に足りなければ「メモリ不足」を返す
    def test_run_returns_shortage_when_not_enough_memory(self):
        result = wire.run({"free_gb": 4.0, "need_gb": 8.0})
        self.assertEqual(result, {"result": "メモリ不足"})

    # 境界: 空き RAM と必要量が同じ値の時は ok になる（以上で判定する）
    def test_run_equal_values_are_ok(self):
        result = wire.run({"free_gb": 8.0, "need_gb": 8.0})
        self.assertEqual(result, {"result": "ok"})

    # 境界: int の値は float の枠に使え、判定は同じになる
    def test_run_accepts_int_for_float_slots(self):
        self.assertEqual(wire.run({"free_gb": 10, "need_gb": 8}), {"result": "ok"})
        self.assertEqual(wire.run({"free_gb": 3, "need_gb": 8}), {"result": "メモリ不足"})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（free_gb）が無い時は ValueError にする
    def test_run_missing_free_gb_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"need_gb": 8.0})

    # 必須キー（need_gb）が無い時は ValueError にする
    def test_run_missing_need_gb_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"free_gb": 8.0})

    # 型が違う時（文字列・None）は ValueError にする
    def test_run_non_number_raises_value_error(self):
        for bad in ("8", None, ["8"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"free_gb": bad, "need_gb": 8.0})
                with self.assertRaises(ValueError):
                    wire.run({"free_gb": 8.0, "need_gb": bad})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"free_gb": True, "need_gb": 8.0})
        with self.assertRaises(ValueError):
            wire.run({"free_gb": 8.0, "need_gb": False})

    # 値域: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"free_gb": -1.0, "need_gb": 8.0})

    # 値域: 有限でない値（inf・nan）は neo 側の ValueError がそのまま出る
    def test_run_non_finite_value_raises_value_error(self):
        for bad in (float("inf"), float("nan")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"free_gb": bad, "need_gb": 8.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"free_gb": 8.0, "need_gb": 8.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda free_gb, need_gb: "ok"):
            out = wire.run({"free_gb": 1.0, "need_gb": 1.0})
        self.assertEqual(out, {"result": "ok"})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"free_gb": 4.0, "need_gb": 8.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_ram_free_check_op")


if __name__ == "__main__":
    unittest.main()
