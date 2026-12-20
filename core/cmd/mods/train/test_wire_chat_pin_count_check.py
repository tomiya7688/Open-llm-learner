# wire_chat_pin_count_check の試験（unittest）。正常系・範囲外（上限ちょうど、超過、負の値、上限 0）、必須キー欠落、型違い（str・float・None・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_pin_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["件数が上限以下の時に ok になることを確かめる","件数が上限を超えた時に ok が False になり problems に一件入ることを確かめる","上限ちょうどは ok になることを確かめる","負の値は neo 側の ValueError になることを確かめる","上限 0 の時の範囲外を確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_pin_count_check as wire


class TestWireChatPinCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が上限より少ない時は ok になり、problems は空になる
    def test_run_returns_ok_when_under_limit(self):
        result = wire.run({"count": 2, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が上限を超えた時は ok が False になり、超過の説明が一件入る
    def test_run_reports_problem_when_over_limit(self):
        result = wire.run({"count": 6, "limit": 5})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["ピン留めの件数が上限を超えています"]},
        )

    # 境界: 上限ちょうどは許容され ok になる
    def test_run_accepts_exact_limit(self):
        result = wire.run({"count": 5, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数 0 は ok になる
    def test_run_accepts_zero_count(self):
        result = wire.run({"count": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が負なら neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": -1, "limit": 5})

    # 範囲外: 上限が 1 未満なら neo 側の ValueError がそのまま出る
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 0, "limit": 0})
        with self.assertRaises(ValueError):
            wire.run({"count": 0, "limit": -3})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 5})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 2})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"pins": 2, "limit": 5})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("3", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad, "limit": 5})
                with self.assertRaises(ValueError):
                    wire.run({"count": 2, "limit": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": True, "limit": 5})
        with self.assertRaises(ValueError):
            wire.run({"count": 2, "limit": False})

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
        with mock.patch.object(wire, "_TARGET", lambda count, limit: True):
            result = wire.run({"count": 1, "limit": 2})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 6, "limit": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_pin_count_check_op")


if __name__ == "__main__":
    unittest.main()
