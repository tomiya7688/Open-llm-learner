# wire_chat_mode_cores_check の試験（unittest）。正常系（light・balanced・full）、範囲外（超過と境界）、必須キー欠落、型違い（str・float・None・bool）、不正な mode、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_mode_cores_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["各方式が範囲内の時に ok になることを確かめる","範囲外の時に ok が False になり problems に理由が一件入ることを確かめる","境界ちょうどは ok になることを確かめる","不正な mode や 1 未満のコア数は neo 側の ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_mode_cores_check as wire

# 範囲外の時に返る理由の文（neo_chat_mode_cores_check の文言と同じ）
_REASON_LIGHT = "軽量の方式は 2 コア以下にする"
_REASON_BALANCED = "標準の方式は全体の半分以下にする"
_REASON_FULL = "全力の方式は全体以下にする"


class TestWireChatModeCoresCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: light で 2 コア以下なら ok になり、problems は空になる
    def test_run_light_ok_when_within_two_cores(self):
        result = wire.run({"mode": "light", "cores": 2, "total": 8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: balanced で全体の半分以下なら ok になる
    def test_run_balanced_ok_when_within_half(self):
        result = wire.run({"mode": "balanced", "cores": 4, "total": 8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: full で全体以下なら ok になる
    def test_run_full_ok_when_within_total(self):
        result = wire.run({"mode": "full", "cores": 8, "total": 8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: light で 2 コアを超えると ok が False になり、理由が一件入る
    def test_run_light_reports_problem_when_over(self):
        result = wire.run({"mode": "light", "cores": 3, "total": 8})
        self.assertEqual(result, {"ok": False, "problems": [_REASON_LIGHT]})

    # 範囲外: balanced で全体の半分を超えると ok が False になる
    def test_run_balanced_reports_problem_when_over_half(self):
        result = wire.run({"mode": "balanced", "cores": 5, "total": 8})
        self.assertEqual(result, {"ok": False, "problems": [_REASON_BALANCED]})

    # 範囲外: full で全体を超えると ok が False になる
    def test_run_full_reports_problem_when_over_total(self):
        result = wire.run({"mode": "full", "cores": 9, "total": 8})
        self.assertEqual(result, {"ok": False, "problems": [_REASON_FULL]})

    # 境界: light の 2 コアちょうどは許容され ok になる
    def test_run_light_accepts_exact_two(self):
        result = wire.run({"mode": "light", "cores": 2, "total": 2})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: balanced の半分ちょうどは許容され ok になる（奇数の全体でも割り算を使わず比べる）
    def test_run_balanced_accepts_exact_half(self):
        result = wire.run({"mode": "balanced", "cores": 3, "total": 6})
        self.assertEqual(result, {"ok": True, "problems": []})
        result = wire.run({"mode": "balanced", "cores": 4, "total": 7})
        self.assertEqual(result, {"ok": False, "problems": [_REASON_BALANCED]})

    # 境界: full の全体ちょうどは許容され ok になる
    def test_run_full_accepts_exact_total(self):
        result = wire.run({"mode": "full", "cores": 4, "total": 4})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 不正な mode は neo 側の ValueError がそのまま出る
    def test_run_unknown_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"mode": "turbo", "cores": 1, "total": 8})

    # 範囲外: コア数が 1 未満は neo 側の ValueError がそのまま出る
    def test_run_cores_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"mode": "light", "cores": 0, "total": 8})
        with self.assertRaises(ValueError):
            wire.run({"mode": "full", "cores": 1, "total": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（mode）が無い時は ValueError にする
    def test_run_missing_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"cores": 2, "total": 8})

    # 必須キー（cores）が無い時は ValueError にする
    def test_run_missing_cores_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"mode": "light", "total": 8})

    # 必須キー（total）が無い時は ValueError にする
    def test_run_missing_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"mode": "light", "cores": 2})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"mode": "light", "core": 2, "total": 8})

    # 型が違う時（str の mode、int でない cores・total）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("2", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mode": "light", "cores": bad, "total": 8})
                with self.assertRaises(ValueError):
                    wire.run({"mode": "light", "cores": 2, "total": bad})
        for bad in (1, 1.5, None, ["a"]):
            with self.subTest(mode=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mode": bad, "cores": 2, "total": 8})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"mode": "light", "cores": True, "total": 8})
        with self.assertRaises(ValueError):
            wire.run({"mode": "light", "cores": 2, "total": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["light", 2, 8])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda mode, cores, total: True):
            result = wire.run({"mode": "light", "cores": 1, "total": 2})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"mode": "balanced", "cores": 5, "total": 8}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_mode_cores_check_op")


if __name__ == "__main__":
    unittest.main()
