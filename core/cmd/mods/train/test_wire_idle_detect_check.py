# wire_idle_detect_check の試験（unittest）。正常系（空き時間・操作中）、境界（閾値ちょうど）、範囲外（負の経過・閾値 0 以下）、必須キー欠落、型違い（float・str・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_idle_detect_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["経過が閾値以上なら「空き時間」になることを確かめる","経過が閾値未満なら「操作中」になることを確かめる","経過が閾値ちょうどの時は「空き時間」になることを確かめる","経過が負の時は neo 側の ValueError になることを確かめる","閾値が 0 以下の時は neo 側の ValueError になることを確かめる","必須キー（elapsed_s・threshold_s）が無い時に ValueError になることを確かめる","型が違う時（float・str・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_idle_detect_check as wire


class TestWireIdleDetectCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 経過が閾値より大きければ「空き時間」を含む result を返す
    def test_run_returns_idle_when_elapsed_exceeds_threshold(self):
        result = wire.run({"elapsed_s": 100, "threshold_s": 60})
        self.assertEqual(result, {"result": "空き時間"})

    # 正常系: 経過が閾値より小さければ「操作中」を返す
    def test_run_returns_busy_when_elapsed_below_threshold(self):
        result = wire.run({"elapsed_s": 10, "threshold_s": 60})
        self.assertEqual(result, {"result": "操作中"})

    # 境界: 経過が閾値ちょうどの時は「空き時間」になる（以上で判定）
    def test_run_equal_elapsed_and_threshold_is_idle(self):
        result = wire.run({"elapsed_s": 60, "threshold_s": 60})
        self.assertEqual(result, {"result": "空き時間"})

    # 境界: 経過が 0 で閾値が 1 の時は「操作中」になる
    def test_run_zero_elapsed_is_busy(self):
        result = wire.run({"elapsed_s": 0, "threshold_s": 1})
        self.assertEqual(result, {"result": "操作中"})

    # 範囲外: 経過が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_elapsed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"elapsed_s": -1, "threshold_s": 60})

    # 範囲外: 閾値が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_threshold_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"elapsed_s": 5, "threshold_s": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（elapsed_s）が無い時は ValueError にする
    def test_run_missing_elapsed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"threshold_s": 60})

    # 必須キー（threshold_s）が無い時は ValueError にする
    def test_run_missing_threshold_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"elapsed_s": 60})

    # 型が違う時（float・str・bool）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        bad_values = (1.5, "60", True, None)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"elapsed_s": bad, "threshold_s": 60})
                with self.assertRaises(ValueError):
                    wire.run({"elapsed_s": 60, "threshold_s": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"elapsed_s": 1, "threshold_s": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda elapsed_s, threshold_s: "差替"):
            out = wire.run({"elapsed_s": 1, "threshold_s": 1})
        self.assertEqual(out, {"result": "差替"})

    # 戻り値が dict の時はそのまま返す（包まない）
    def test_run_passes_dict_result_through(self):
        with mock.patch.object(wire, "_TARGET", lambda elapsed_s, threshold_s: {"k": 1}):
            out = wire.run({"elapsed_s": 1, "threshold_s": 1})
        self.assertEqual(out, {"k": 1})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"elapsed_s": 5, "threshold_s": 60}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_idle_detect_check_op")


if __name__ == "__main__":
    unittest.main()
