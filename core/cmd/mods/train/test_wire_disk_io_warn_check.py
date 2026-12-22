# wire_disk_io_warn_check の試験（unittest）。正常系（上限以下・上限超過）、境界（上限と同じ値は ok）、neo 側の範囲外（負の書き込み量・上限 0 以下）、必須キー欠落、型違い（文字列・None・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_disk_io_warn_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下の時に ok が True で problems が空になることを確かめる","上限を超える時に ok が False で問題が一件になることを確かめる","上限と同じ値は ok になることを確かめる","負の書き込み量や 0 以下の上限は neo 側の ValueError になることを確かめる","必須キー（write_mb_s・limit_mb_s）が無い時に ValueError になることを確かめる","型が違う時（文字列・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_disk_io_warn_check as wire


class TestWireDiskIoWarnCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 書き込み量が上限より小さい時は ok が True で problems が空になる
    def test_run_ok_when_below_limit(self):
        result = wire.run({"write_mb_s": 10.0, "limit_mb_s": 50.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 書き込み量が上限を超えると ok が False で「書き込みが多すぎる」が一件入る
    def test_run_problem_when_above_limit(self):
        result = wire.run({"write_mb_s": 80.0, "limit_mb_s": 50.0})
        self.assertEqual(result, {"ok": False, "problems": ["書き込みが多すぎる"]})

    # 境界: 書き込み量が上限と同じ値の時は ok とする（超えた時だけ問題）
    def test_run_ok_when_equal_to_limit(self):
        result = wire.run({"write_mb_s": 50.0, "limit_mb_s": 50.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 書き込み量 0 は正常な値として ok になる
    def test_run_zero_write_is_ok(self):
        result = wire.run({"write_mb_s": 0, "limit_mb_s": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 数値の型: int の値（整数）も数値として受け付ける
    def test_run_accepts_int_values(self):
        result = wire.run({"write_mb_s": 100, "limit_mb_s": 50})
        self.assertEqual(result, {"ok": False, "problems": ["書き込みが多すぎる"]})

    # 範囲外: 書き込み量が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_write_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"write_mb_s": -1.0, "limit_mb_s": 50.0})

    # 範囲外: 上限が 0 以下の時は neo 側の ValueError がそのまま出る
    def test_run_non_positive_limit_raises_value_error(self):
        for bad in (0, -5.0):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"write_mb_s": 1.0, "limit_mb_s": bad})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（limit_mb_s）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"write_mb_s": 1.0})

    # 必須キー（write_mb_s）が無い時は ValueError にする
    def test_run_missing_write_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit_mb_s": 1.0})

    # 型が違う時（数値でない）は ValueError にする
    def test_run_non_number_raises_value_error(self):
        for bad in ("10", None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"write_mb_s": bad, "limit_mb_s": 50.0})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"write_mb_s": True, "limit_mb_s": 50.0})
        with self.assertRaises(ValueError):
            wire.run({"write_mb_s": 1.0, "limit_mb_s": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"write_mb_s": 1.0, "limit_mb_s": 2.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda write_mb_s, limit_mb_s: True):
            out = wire.run({"write_mb_s": 1.0, "limit_mb_s": 2.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"write_mb_s": 80.0, "limit_mb_s": 50.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_disk_io_warn_check_op")


if __name__ == "__main__":
    unittest.main()
