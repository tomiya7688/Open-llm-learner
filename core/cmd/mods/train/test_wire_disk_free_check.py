# wire_disk_free_check の試験（unittest）。正常系（空きが足りる・ちょうど同じ・不足）、境界（0 同士・ちょうど同じ）、範囲外（負の値）、必須キー欠落、型違い（bool・float・str）、params の型違い、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_disk_free_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["空きが必要量以上の時に ok が True になることを確かめる","ちょうど同じ量の時に ok が True になることを確かめる","空きが足りない時に ok が False と不足の問題一件になることを確かめる","0 同士の時に ok が True になることを確かめる","必須キー（free_bytes・required_bytes）が無い時に ValueError になることを確かめる","bool・float・str の値の時に ValueError になることを確かめる","負の値の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略された時に空の dict とみなされ、必須キー欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_disk_free_check as wire


class TestWireDiskFreeCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空きが必要量より多ければ ok が True で問題が無い
    def test_run_ok_when_free_exceeds_required(self):
        result = wire.run({"free_bytes": 100, "required_bytes": 50})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空きと必要量がちょうど同じなら ok が True になる
    def test_run_ok_when_free_equals_required(self):
        result = wire.run({"free_bytes": 50, "required_bytes": 50})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空きが足りなければ ok が False で、不足の問題が一件入る
    def test_run_not_ok_when_free_is_short(self):
        result = wire.run({"free_bytes": 49, "required_bytes": 50})
        self.assertEqual(result, {"ok": False, "problems": ["空き容量が不足"]})

    # 境界: 0 同士（必要量 0）なら ok が True になる
    def test_run_zero_free_and_zero_required_is_ok(self):
        result = wire.run({"free_bytes": 0, "required_bytes": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空きが 0 で必要量が 1 以上なら ok が False になる
    def test_run_zero_free_with_required_is_not_ok(self):
        result = wire.run({"free_bytes": 0, "required_bytes": 1})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、free_bytes が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（free_bytes）が無い時は ValueError にする
    def test_run_missing_free_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"required_bytes": 10})

    # 必須キー（required_bytes）が無い時は ValueError にする
    def test_run_missing_required_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"free_bytes": 10})

    # 型が違う時（bool）は整数として扱わず ValueError にする
    def test_run_bool_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"free_bytes": True, "required_bytes": 1})
        with self.assertRaises(ValueError):
            wire.run({"free_bytes": 1, "required_bytes": False})

    # 型が違う時（float・str）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in (1.5, "10", None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"free_bytes": bad, "required_bytes": 1})
                with self.assertRaises(ValueError):
                    wire.run({"free_bytes": 1, "required_bytes": bad})

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"free_bytes": -1, "required_bytes": 0})
        with self.assertRaises(ValueError):
            wire.run({"free_bytes": 0, "required_bytes": -1})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10, 5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda free_bytes, required_bytes: True):
            out = wire.run({"free_bytes": 1, "required_bytes": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"free_bytes": 3, "required_bytes": 9}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、必要な値だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"free_bytes": 10, "required_bytes": 5, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_disk_free_check_op")


if __name__ == "__main__":
    unittest.main()
