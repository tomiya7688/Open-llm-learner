# wire_window_wrap_check の試験（unittest）。正常系（窓の中・外）、夜をまたがない窓、境界（開始と終了の時）、時の範囲外、必須キー欠落、型違い（bool・float・文字列・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_window_wrap_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["夜をまたぐ窓の中の時に ok が True になることを確かめる","夜をまたぐ窓の外の時に ok が False と問題の説明になることを確かめる","夜をまたがない窓は neo の結果がそのまま返ることを確かめる","開始と終了の時の境界を確かめる","時が範囲外（24・-1）の時に neo 側の ValueError になることを確かめる","必須キー（start・end・now）が無い時に ValueError になることを確かめる","型が違う時（bool・float・文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_window_wrap_check as wire


class TestWireWindowWrapCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 夜をまたぐ窓（22〜6）の中の 23 時は ok が True で問題が空になる
    def test_run_ok_inside_overnight_window_late(self):
        result = wire.run({"start": 22, "end": 6, "now": 23})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 夜をまたぐ窓の中の 3 時（終了より前）は ok が True になる
    def test_run_ok_inside_overnight_window_early(self):
        result = wire.run({"start": 22, "end": 6, "now": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 夜をまたぐ窓の外の 12 時は ok が False で「学習の時間帯の外」の一件になる
    def test_run_outside_overnight_window(self):
        result = wire.run({"start": 22, "end": 6, "now": 12})
        self.assertEqual(result, {"ok": False, "problems": ["学習の時間帯の外"]})

    # 範囲外: 夜をまたがない窓（6〜22）は neo の結果（夜をまたぐ窓ではない）がそのまま返る
    def test_run_non_overnight_window_passes_neo_result(self):
        result = wire.run({"start": 6, "end": 22, "now": 10})
        self.assertEqual(result, {"ok": False, "problems": ["夜をまたぐ窓ではない"]})

    # 境界: 開始の時（22）は窓に入るので ok が True になる
    def test_run_boundary_now_equals_start(self):
        result = wire.run({"start": 22, "end": 6, "now": 22})
        self.assertTrue(result["ok"])

    # 境界: 終了の時（6）は窓の外なので ok が False になる
    def test_run_boundary_now_equals_end(self):
        result = wire.run({"start": 22, "end": 6, "now": 6})
        self.assertFalse(result["ok"])

    # 範囲外: 時が 0〜23 の外（24・-1）なら neo 側の ValueError がそのまま出る
    def test_run_hour_out_of_range_raises_value_error(self):
        for bad in (24, -1):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"start": 22, "end": 6, "now": bad})

    # 省略: params を省略すると空の dict とみなされ、start が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（start）が無い時は ValueError にする
    def test_run_missing_start_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"end": 6, "now": 3})

    # 必須キー（end）が無い時は ValueError にする
    def test_run_missing_end_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start": 22, "now": 3})

    # 必須キー（now）が無い時は ValueError にする
    def test_run_missing_now_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start": 22, "end": 6})

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start": True, "end": 6, "now": 3})

    # 型が違う時（float や文字列や None）は ValueError にする
    def test_run_non_int_hour_raises_value_error(self):
        for bad in (22.0, "22", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"start": bad, "end": 6, "now": 3})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"start": 22, "end": 6, "now": 3}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda start, end, now: True):
            out = wire.run({"start": 22, "end": 6, "now": 3})
        self.assertEqual(out, {"result": True})

    # 引数の名前は宣言表の型で検査される（neo に型ヒントが無くても int の検査が効く）
    def test_declared_types_are_used_when_no_hints(self):
        self.assertEqual(wire._DECLARED_TYPES, {"start": int, "end": int, "now": int})

    # 余分なキーは neo の引数として渡さず、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"start": 22, "end": 6, "now": 3, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"start": 22, "end": 6, "now": 12}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_window_wrap_check_op")


if __name__ == "__main__":
    unittest.main()
