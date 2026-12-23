# wire_storage_cap_check の試験（unittest）。正常系（上限以内・上限ちょうど・上限超過）、境界（合計 0）、範囲外（負の合計・上限 0 未満）、必須キー欠落、型違い（bool・float・str）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_storage_cap_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["合計が上限以内の時に ok が True で problems が空になることを確かめる","合計が上限ちょうどの時に ok が True になることを確かめる","合計が上限を超える時に ok が False と「保存の上限超過」の一件になることを確かめる","合計が 0 の時に ok が True になることを確かめる","合計が負の時に neo 側の ValueError になることを確かめる","上限が 0 の時に neo 側の ValueError になることを確かめる","必須キー（total_bytes・cap_bytes）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","引数に無い余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_storage_cap_check as wire


class TestWireStorageCapCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 合計が上限以内なら ok が True で problems は空になる
    def test_run_ok_when_under_cap(self):
        result = wire.run({"total_bytes": 10, "cap_bytes": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 合計が上限ちょうどなら上限以内として ok が True になる
    def test_run_ok_when_equal_to_cap(self):
        result = wire.run({"total_bytes": 100, "cap_bytes": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 合計が上限を超えると ok が False になり、「保存の上限超過」の一件が入る
    def test_run_reports_problem_when_over_cap(self):
        result = wire.run({"total_bytes": 101, "cap_bytes": 100})
        self.assertEqual(result, {"ok": False, "problems": ["保存の上限超過"]})

    # 境界: 合計が 0 で上限が 1 なら ok が True になる
    def test_run_zero_total_is_ok(self):
        result = wire.run({"total_bytes": 0, "cap_bytes": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 合計が負の時は neo 側の ValueError になる
    def test_run_negative_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total_bytes": -1, "cap_bytes": 100})

    # 範囲外: 上限が 0 の時は neo 側の ValueError になる
    def test_run_cap_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total_bytes": 0, "cap_bytes": 0})

    # 必須キー: params を省略すると空の dict とみなされ、total_bytes が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー: total_bytes か cap_bytes が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"cap_bytes": 100})
        with self.assertRaises(ValueError):
            wire.run({"total_bytes": 10})

    # 型違い: bool は整数として扱わず、どちらの引数でも ValueError にする
    def test_run_bool_is_rejected_as_int(self):
        with self.assertRaises(ValueError):
            wire.run({"total_bytes": True, "cap_bytes": 100})
        with self.assertRaises(ValueError):
            wire.run({"total_bytes": 10, "cap_bytes": False})

    # 型違い: float や str など int 以外は ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in (1.5, "10", None, [10]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"total_bytes": bad, "cap_bytes": 100})
                with self.assertRaises(ValueError):
                    wire.run({"total_bytes": 10, "cap_bytes": bad})

    # params の型違い: list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10, 100])

    # params の型違い: None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値の包み: neo の戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda total_bytes, cap_bytes: True):
            out = wire.run({"total_bytes": 10, "cap_bytes": 100})
        self.assertEqual(out, {"result": True})

    # 不変: run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"total_bytes": 101, "cap_bytes": 100}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキー: 関数の引数に無いキーは無視され、結果に影響しない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"total_bytes": 10, "cap_bytes": 100, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_storage_cap_check_op")


if __name__ == "__main__":
    unittest.main()
