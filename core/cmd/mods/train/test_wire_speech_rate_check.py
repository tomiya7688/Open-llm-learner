# wire_speech_rate_check の試験（unittest）。正常系（範囲内）、境界（0.5 と 2.0）、範囲外、int の受け付け、bool と文字列と None の拒否、必須キー欠落、params の型違い、非 dict の結果の包み、NaN、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_speech_rate_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の速度で ok が True になることを確かめる","0.5 と 2.0 の境界が範囲内になることを確かめる","範囲外の速度で problems に「速度の範囲外」が入ることを確かめる","int を float の引数として受け付けることを確かめる","bool・文字列・None を ValueError にすることを確かめる","rate が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","NaN が範囲外として扱われることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_speech_rate_check as wire


class TestWireSpeechRateCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の速度（1.0）なら ok が True で problems は空
    def test_run_ok_for_rate_in_range(self):
        result = wire.run({"rate": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0.5 と上限 2.0 は範囲内として ok が True になる
    def test_run_boundaries_are_inclusive(self):
        for rate in (0.5, 2.0):
            with self.subTest(rate=rate):
                self.assertEqual(wire.run({"rate": rate}), {"ok": True, "problems": []})

    # 範囲外: 下限を下回る（0.4）と上限を超える（2.1）時は「速度の範囲外」が一件入る
    def test_run_out_of_range_lists_problem(self):
        for rate in (0.4, 2.1):
            with self.subTest(rate=rate):
                result = wire.run({"rate": rate})
                self.assertEqual(result, {"ok": False, "problems": ["速度の範囲外"]})

    # int は float の引数として受け付ける（1 は範囲内）
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"rate": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # int の範囲外（3）も neo 側の判定どおり ok が False になる
    def test_run_int_out_of_range(self):
        result = wire.run({"rate": 3})
        self.assertEqual(result, {"ok": False, "problems": ["速度の範囲外"]})

    # bool は数値として扱わないため ValueError にする（True と False の両方）
    def test_run_bool_rate_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_numeric_rate_raises_value_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 必須キー（rate）が無い時は ValueError にする。省略（params 無し）も同じ
    def test_run_missing_rate_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda rate: True):
            out = wire.run({"rate": 1.0})
        self.assertEqual(out, {"result": True})

    # 引数は neo へ正しく渡される（rate の値がそのまま届く）
    def test_run_passes_rate_to_neo(self):
        calls = []

        # 呼び出された引数を記録し、neo と同じ形の dict を返す（型ヒントは関数に残す）
        def recorder(rate: float) -> dict:
            calls.append(rate)
            return {"ok": True, "problems": []}

        with mock.patch.object(wire, "_TARGET", recorder):
            wire.run({"rate": 1.5})
        self.assertEqual(calls, [1.5])

    # NaN は範囲外として扱われ、ok が False になる（比較が偽になるため）
    def test_run_nan_is_out_of_range(self):
        result = wire.run({"rate": float("nan")})
        self.assertEqual(result, {"ok": False, "problems": ["速度の範囲外"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"rate": 3.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_speech_rate_check_op")


if __name__ == "__main__":
    unittest.main()
