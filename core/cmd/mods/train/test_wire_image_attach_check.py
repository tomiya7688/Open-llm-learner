# wire_image_attach_check の試験（unittest）。正常系（上限以下・上限ちょうど・上限超過）、境界（0 枚・上限 1）、範囲外（枚数が負・上限が 0）、必須キー欠落、型違い（str・float・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_image_attach_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下で ok が True になることを確かめる","上限ちょうどは ok が True になることを確かめる","上限を超えると ok が False と問題の一覧になることを確かめる","枚数 0 と上限 1 の境界を確かめる","枚数が負、上限が 0 の範囲外で ValueError になることを確かめる","必須キー（attach_count・limit）が無い時に ValueError になることを確かめる","型が違う時（str・float・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_image_attach_check as wire


class TestWireImageAttachCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 枚数が上限以下なら ok が True で問題は空
    def test_run_ok_when_under_limit(self):
        result = wire.run({"attach_count": 2, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 枚数が上限ちょうどなら ok が True になる
    def test_run_ok_when_equal_to_limit(self):
        result = wire.run({"attach_count": 5, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 枚数が上限を超えると ok が False で「添付枚数が上限超過」の問題が一件入る
    def test_run_over_limit_reports_problem(self):
        result = wire.run({"attach_count": 6, "limit": 5})
        self.assertEqual(result, {"ok": False, "problems": ["添付枚数が上限超過"]})

    # 境界: 枚数 0 は ok が True になる
    def test_run_zero_attachments_is_ok(self):
        result = wire.run({"attach_count": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 1 で枚数 2 なら超過になる
    def test_run_limit_one_exceeded(self):
        result = wire.run({"attach_count": 2, "limit": 1})
        self.assertFalse(result["ok"])

    # 範囲外: 枚数が負なら neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"attach_count": -1, "limit": 3})

    # 範囲外: 上限が 0 なら neo 側の ValueError がそのまま出る
    def test_run_limit_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"attach_count": 1, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（attach_count）が無い時は ValueError にする
    def test_run_missing_attach_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 3})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"attach_count": 1})

    # 型が違う時（文字列・小数・bool）は ValueError にする
    def test_run_wrong_types_raise_value_error(self):
        cases = [
            {"attach_count": "2", "limit": 5},
            {"attach_count": 2.0, "limit": 5},
            {"attach_count": True, "limit": 5},
            {"attach_count": 2, "limit": "5"},
            {"attach_count": 2, "limit": 5.0},
            {"attach_count": 2, "limit": False},
        ]
        for params in cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([2, 5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda attach_count, limit: True):
            out = wire.run({"attach_count": 1, "limit": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"attach_count": 9, "limit": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_image_attach_check_op")


if __name__ == "__main__":
    unittest.main()
