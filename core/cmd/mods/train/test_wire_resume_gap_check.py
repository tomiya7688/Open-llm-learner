# wire_resume_gap_check の試験（unittest）。正常系（猶予内）、境界（経過と上限が等しい時、経過 0）、範囲外（猶予切れ、負の経過、上限 0）、必須キー欠落、型違い（bool・float・str）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_resume_gap_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["経過が上限以内なら ok が True で problems が空になることを確かめる","経過が上限を超えると「再開の猶予切れ」の一件になることを確かめる","経過と上限が等しい時と経過 0 の時の境界を確かめる","負の経過や 1 未満の上限は neo 側の ValueError になることを確かめる","必須キー（gap_minutes・limit_minutes）が無い時に ValueError になることを確かめる","bool・float・str の型違いに ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_resume_gap_check as wire


class TestWireResumeGapCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 経過が上限より小さい時は ok が True で problems が空になる
    def test_run_ok_when_gap_within_limit(self):
        result = wire.run({"gap_minutes": 5, "limit_minutes": 30})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 経過が上限を超えると「再開の猶予切れ」の一件になる
    def test_run_problem_when_gap_exceeds_limit(self):
        result = wire.run({"gap_minutes": 31, "limit_minutes": 30})
        self.assertEqual(result, {"ok": False, "problems": ["再開の猶予切れ"]})

    # 境界: 経過と上限が等しい時は上限以下として ok になる
    def test_run_ok_when_gap_equals_limit(self):
        result = wire.run({"gap_minutes": 30, "limit_minutes": 30})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 経過が 0 の時は ok になる
    def test_run_ok_when_gap_is_zero(self):
        result = wire.run({"gap_minutes": 0, "limit_minutes": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限が 1 で経過が 2 の時は猶予切れになる
    def test_run_problem_with_minimum_limit(self):
        result = wire.run({"gap_minutes": 2, "limit_minutes": 1})
        self.assertEqual(result, {"ok": False, "problems": ["再開の猶予切れ"]})

    # 範囲外: 経過が負なら neo 側の ValueError がそのまま出る
    def test_run_negative_gap_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"gap_minutes": -1, "limit_minutes": 30})

    # 範囲外: 上限が 0 なら neo 側の ValueError がそのまま出る
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"gap_minutes": 1, "limit_minutes": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（gap_minutes）が無い時は ValueError にする
    def test_run_missing_gap_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit_minutes": 30})

    # 必須キー（limit_minutes）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"gap_minutes": 5})

    # 型違い: bool は整数の引数として扱わず ValueError にする（両方の slot で確かめる）
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"gap_minutes": True, "limit_minutes": 30})
        with self.assertRaises(ValueError):
            wire.run({"gap_minutes": 5, "limit_minutes": False})

    # 型違い: float や str は int でないので ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in (5.0, "5", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"gap_minutes": bad, "limit_minutes": 30})
                with self.assertRaises(ValueError):
                    wire.run({"gap_minutes": 5, "limit_minutes": bad})

    # 余分なキーは無視され、必要なキーだけで判定される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"gap_minutes": 1, "limit_minutes": 2, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([5, 30])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda gap_minutes, limit_minutes: True):
            out = wire.run({"gap_minutes": 1, "limit_minutes": 2})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"gap_minutes": 31, "limit_minutes": 30}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_resume_gap_check_op")


if __name__ == "__main__":
    unittest.main()
