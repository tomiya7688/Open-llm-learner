# wire_resume_download_check の試験（unittest）。正常系（範囲内・境界）、範囲外（負の値・total 超え）、総数の誤り（total が 1 未満）、型違い（bool・float）、必須キー欠落、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_resume_download_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["取得位置が範囲内なら ok が True で problems が空になることを確かめる","境界（0 と total）が範囲内になることを確かめる","範囲外（負の値・total 超え）は ok が False で問題の説明が一件になることを確かめる","total が 1 未満の時に neo 側の ValueError になることを確かめる","bool と float の型違いに ValueError になることを確かめる","必須キー（fetched・total）が無い時に ValueError になることを確かめる","params を省略した時に必須キー欠落で ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_resume_download_check as wire


class TestWireResumeDownloadCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 取得位置が範囲内なら ok が True で problems は空になる
    def test_run_returns_ok_when_in_range(self):
        result = wire.run({"fetched": 500, "total": 1000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 取得位置が 0 の時は再開できるので ok が True になる
    def test_run_zero_fetched_is_ok(self):
        result = wire.run({"fetched": 0, "total": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 取得位置が total と同じ時（取得完了）も範囲内として ok が True になる
    def test_run_fetched_equal_total_is_ok(self):
        result = wire.run({"fetched": 10, "total": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 取得位置が負の時は ok が False で問題の説明が一件になる
    def test_run_negative_fetched_is_out_of_range(self):
        result = wire.run({"fetched": -1, "total": 10})
        self.assertEqual(result, {"ok": False, "problems": ["取得位置が範囲外"]})

    # 範囲外: 取得位置が total を超える時は ok が False になる
    def test_run_fetched_over_total_is_out_of_range(self):
        result = wire.run({"fetched": 11, "total": 10})
        self.assertEqual(result, {"ok": False, "problems": ["取得位置が範囲外"]})

    # 総数の誤り: total が 0 の時は呼び出しの誤りとして neo 側の ValueError がそのまま出る
    def test_run_total_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fetched": 0, "total": 0})

    # 総数の誤り: total が負の時も neo 側の ValueError がそのまま出る
    def test_run_negative_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fetched": 0, "total": -5})

    # 型違い: fetched が bool の時は ValueError にする（True を 1 として扱わない）
    def test_run_bool_fetched_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fetched": True, "total": 10})

    # 型違い: total が bool の時は ValueError にする
    def test_run_bool_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fetched": 0, "total": False})

    # 型違い: fetched が float の時は ValueError にする
    def test_run_float_fetched_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fetched": 1.0, "total": 10})

    # 必須キー（fetched）が無い時は ValueError にする
    def test_run_missing_fetched_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total": 10})

    # 必須キー（total）が無い時は ValueError にする
    def test_run_missing_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fetched": 5})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"fetched": 0, "total": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda fetched, total: True):
            out = wire.run({"fetched": 0, "total": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"fetched": 11, "total": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_resume_download_check_op")


if __name__ == "__main__":
    unittest.main()
