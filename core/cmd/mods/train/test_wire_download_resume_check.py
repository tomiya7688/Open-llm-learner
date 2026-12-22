# wire_download_resume_check の試験（unittest）。正常系（再開できる・全部受信済み）、境界（受信済みが 0・全体より 1 少ない時）、範囲外（負の受信済み・全体 0）、必須キー欠落、型違い（bool・文字列・小数）、params の型違い（list・None・省略）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_download_resume_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["受信済みが全体より少ない時に ok が True になることを確かめる","受信済みが全体と同じ時に「既に全部受信済み」の問題が入ることを確かめる","受信済みが 0 の時に再開できることを確かめる","範囲外の値（受信済みが負、全体が 0）で neo 側の ValueError になることを確かめる","必須キー（received・total）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略時は必須キー欠落として ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_download_resume_check as wire


class TestWireDownloadResumeCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 受信済みが全体より少なければ再開でき、問題は空の一覧になる
    def test_run_resumable_when_partially_received(self):
        result = wire.run({"received": 5, "total": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 受信済みが 0 でも全体が 1 以上なら再開できる
    def test_run_resumable_from_zero_received(self):
        result = wire.run({"received": 0, "total": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 受信済みが全体より 1 少ない時も再開できる
    def test_run_resumable_one_byte_short(self):
        result = wire.run({"received": 9, "total": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 受信済みが全体と同じなら「既に全部受信済み」の問題が入り、ok は False になる
    def test_run_not_resumable_when_fully_received(self):
        result = wire.run({"received": 10, "total": 10})
        self.assertEqual(result, {"ok": False, "problems": ["既に全部受信済み"]})

    # 範囲外: 受信済みが全体を超える時も全部受信済みとして扱う
    def test_run_not_resumable_when_received_exceeds_total(self):
        result = wire.run({"received": 12, "total": 10})
        self.assertEqual(result, {"ok": False, "problems": ["既に全部受信済み"]})

    # 範囲外: 受信済みが負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_received_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"received": -1, "total": 10})

    # 範囲外: 全体が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"received": 0, "total": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（received）が無い時は ValueError にする
    def test_run_missing_received_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total": 10})

    # 必須キー（total）が無い時は ValueError にする
    def test_run_missing_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"received": 5})

    # 型が違う時（bool・文字列・小数）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        bad_cases = [
            {"received": True, "total": 10},
            {"received": 5, "total": False},
            {"received": "5", "total": 10},
            {"received": 5, "total": "10"},
            {"received": 5.0, "total": 10},
            {"received": 5, "total": None},
        ]
        for params in bad_cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([5, 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは無視され、必須キーだけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"received": 1, "total": 2, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda received, total: True):
            out = wire.run({"received": 5, "total": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"received": 5, "total": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_download_resume_check_op")


if __name__ == "__main__":
    unittest.main()
