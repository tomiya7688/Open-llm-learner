# wire_resume_point_check の試験（unittest）。正常系（続きから再開できる・終わりを超える）、境界（step と total_steps が同じ、step が 0、total_steps が 1）、範囲外（neo 側の ValueError）、必須キー欠落、型違い（bool・float・str）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_resume_point_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["step が total_steps より小さい時に ok が True になることを確かめる","step が total_steps 以上の時に ok が False と理由 1 件になることを確かめる","step が 0 の境界で ok が True になることを確かめる","total_steps が 1 の境界で neo 側の判定が通ることを確かめる","step が負の時に neo 側の ValueError になることを確かめる","total_steps が 0 の時に neo 側の ValueError になることを確かめる","必須キー（step・total_steps）が無い時に ValueError にする","型が違う時（bool・float・str）に ValueError にする","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_resume_point_check as wire


class TestWireResumePointCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: step が total_steps より小さければ続きから再開できるので ok が True になる
    def test_run_ok_when_step_before_total(self):
        result = wire.run({"step": 2, "total_steps": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: step が total_steps 以上なら ok が False で理由を 1 件返す
    def test_run_not_ok_when_step_reaches_total(self):
        result = wire.run({"step": 5, "total_steps": 5})
        self.assertEqual(result, {"ok": False, "problems": ["再開位置が終わりを超える"]})

    # 範囲外: step が total_steps を超えても ok が False になる
    def test_run_not_ok_when_step_exceeds_total(self):
        result = wire.run({"step": 9, "total_steps": 5})
        self.assertEqual(result, {"ok": False, "problems": ["再開位置が終わりを超える"]})

    # 境界: step が 0 なら最初から始められるので ok が True になる
    def test_run_ok_at_step_zero(self):
        result = wire.run({"step": 0, "total_steps": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: total_steps が 1 で step が 0 の時だけ ok が True になる（step が 1 なら終わり）
    def test_run_total_one_boundary(self):
        self.assertTrue(wire.run({"step": 0, "total_steps": 1})["ok"])
        self.assertFalse(wire.run({"step": 1, "total_steps": 1})["ok"])

    # 範囲外: step が負なら neo 側の ValueError がそのまま出る
    def test_run_negative_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"step": -1, "total_steps": 3})

    # 範囲外: total_steps が 0 なら neo 側の ValueError がそのまま出る
    def test_run_zero_total_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"step": 0, "total_steps": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（step）が無い時は ValueError にする
    def test_run_missing_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total_steps": 3})

    # 必須キー（total_steps）が無い時は ValueError にする
    def test_run_missing_total_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"step": 1})

    # 型が違う時（bool・float・str）は ValueError にする（bool は int として扱わない）
    def test_run_wrong_type_raises_value_error(self):
        bad_values = (True, 1.5, "2")
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"step": bad, "total_steps": 3})
                with self.assertRaises(ValueError):
                    wire.run({"step": 1, "total_steps": bad})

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
        with mock.patch.object(wire, "_TARGET", lambda step, total_steps: True):
            out = wire.run({"step": 1, "total_steps": 3})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"step": 4, "total_steps": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_resume_point_check_op")


if __name__ == "__main__":
    unittest.main()
