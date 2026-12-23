# wire_speed_mode_threads_check の試験（unittest）。正常系（eco・balanced・fast の有効な組み合わせ）、範囲外（未知の速さ・コア数 0）、型違い（bool・文字列・小数）、必須キー欠落、省略と非 dict の params、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_speed_mode_threads_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["有効な組み合わせで neo の結果（ok と problems）がそのまま返ることを確かめる","未知の速さの設定や 1 未満のコア数を neo 側の ValueError にすることを確かめる","bool・文字列・小数の型違いを wire 側の ValueError にすることを確かめる","必須キー（speed_mode・cores）が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_speed_mode_threads_check as wire


class TestWireSpeedModeThreadsCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: eco・コア数 4 は上限 1 でコア数以内なので ok が True になる
    def test_run_eco_is_ok(self):
        result = wire.run({"speed_mode": "eco", "cores": 4})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: balanced・コア数 3 は上限 2 でコア数以内なので ok が True になる
    def test_run_balanced_odd_cores_is_ok(self):
        result = wire.run({"speed_mode": "balanced", "cores": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: fast・コア数 1 は上限 1 で、コア数と一致しても ok が True になる
    def test_run_fast_single_core_is_ok(self):
        result = wire.run({"speed_mode": "fast", "cores": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 戻り値は neo の結果と同じ dict で、余分なキーを足さない
    def test_run_returns_neo_dict_unchanged(self):
        result = wire.run({"speed_mode": "fast", "cores": 8})
        self.assertEqual(set(result.keys()), {"ok", "problems"})

    # 範囲外: 未知の速さの設定は neo 側の ValueError にする
    def test_run_unknown_speed_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed_mode": "turbo", "cores": 4})

    # 範囲外: コア数が 0 の時は neo 側の ValueError にする
    def test_run_zero_cores_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed_mode": "eco", "cores": 0})

    # 型違い: コア数が bool の時は、整数ではないので wire 側で ValueError にする
    def test_run_bool_cores_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed_mode": "eco", "cores": True})

    # 型違い: コア数が小数や文字列の時は ValueError にする
    def test_run_non_int_cores_raises_value_error(self):
        for bad in (2.0, "4", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"speed_mode": "eco", "cores": bad})

    # 型違い: 速さの設定が文字列でない時（bool を含む）は ValueError にする
    def test_run_non_str_speed_mode_raises_value_error(self):
        for bad in (True, 1, None, ["eco"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"speed_mode": bad, "cores": 4})

    # 必須キー（speed_mode）が無い時は ValueError にする
    def test_run_missing_speed_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"cores": 4})

    # 必須キー（cores）が無い時は ValueError にする
    def test_run_missing_cores_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed_mode": "eco"})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"speed_mode": "eco", "cores": 4}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda speed_mode, cores: True):
            out = wire.run({"speed_mode": "eco", "cores": 4})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"speed_mode": "balanced", "cores": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_speed_mode_threads_check_op")


if __name__ == "__main__":
    unittest.main()
