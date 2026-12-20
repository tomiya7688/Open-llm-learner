# wire_chat_stream_delay_ms_check の試験（unittest）。正常系・範囲外（上限ちょうど、超過、負の値）、必須キー欠落、型違い（str・float・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_stream_delay_ms_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["間隔が 0〜500 の範囲内の時に ok になることを確かめる","範囲外（超過・負）の時に ok が False になり problems に一件入ることを確かめる","範囲の両端（0 と 500）は ok になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_stream_delay_ms_check as wire


class TestWireChatStreamDelayMsCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲の中（0 より大きく 500 より小さい）の値は ok になり、problems は空になる
    def test_run_returns_ok_within_range(self):
        result = wire.run({"ms": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 500 を超えた時は ok が False になり、「間隔が範囲外」が一件入る
    def test_run_reports_problem_when_over_range(self):
        result = wire.run({"ms": 501})
        self.assertEqual(result, {"ok": False, "problems": ["間隔が範囲外"]})

    # 範囲外: 負の値は neo 側で範囲外として扱われ、ok が False になる（ValueError ではない）
    def test_run_reports_problem_when_negative(self):
        result = wire.run({"ms": -1})
        self.assertEqual(result, {"ok": False, "problems": ["間隔が範囲外"]})

    # 境界: 下限ちょうど（0）は許容され ok になる
    def test_run_accepts_lower_bound(self):
        result = wire.run({"ms": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限ちょうど（500）は許容され ok になる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"ms": 500})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（ms）が無い時は ValueError にする
    def test_run_missing_ms_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"delay_ms": 100})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("100", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ms": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"ms": True})
        with self.assertRaises(ValueError):
            wire.run({"ms": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([100])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda ms: True):
            result = wire.run({"ms": 1})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"ms": 501}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_stream_delay_ms_check_op")


if __name__ == "__main__":
    unittest.main()
