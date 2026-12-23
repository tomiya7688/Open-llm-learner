# wire_overlap_check の試験（unittest）。正常系（重なりが小さい・境界の等しい値）、範囲外（重なりが大きい）、必須キー欠落、型違い（bool・float・str）、値の範囲外（0 や負）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_overlap_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["重なりがチャンク長未満の時に ok が True で problems が空になることを確かめる","重なりがチャンク長以上の時に ok が False で理由が入ることを確かめる","必須キー（chunk_len・overlap）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str）に ValueError になることを確かめる","値の範囲が不正な時（chunk_len が 0、overlap が負）に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_overlap_check as wire


class TestWireOverlapCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 重なりがチャンク長未満なら ok が True で problems が空になる
    def test_run_ok_when_overlap_less_than_chunk(self):
        result = wire.run({"chunk_len": 10, "overlap": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 重なりが 0 でも妥当とする
    def test_run_ok_with_zero_overlap(self):
        result = wire.run({"chunk_len": 1, "overlap": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 重なりがチャンク長と等しい時は不正（problems に理由が入る）
    def test_run_not_ok_when_overlap_equals_chunk(self):
        result = wire.run({"chunk_len": 5, "overlap": 5})
        self.assertEqual(result, {"ok": False, "problems": ["重なりが大きすぎる"]})

    # 範囲外: 重なりがチャンク長より大きい時も不正になる
    def test_run_not_ok_when_overlap_greater_than_chunk(self):
        result = wire.run({"chunk_len": 4, "overlap": 9})
        self.assertEqual(result, {"ok": False, "problems": ["重なりが大きすぎる"]})

    # 省略: params を省略すると空の dict とみなされ、chunk_len が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（chunk_len）が無い時は ValueError にする
    def test_run_missing_chunk_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"overlap": 1})

    # 必須キー（overlap）が無い時は ValueError にする
    def test_run_missing_overlap_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"chunk_len": 3})

    # 型が違う時（bool）は、整数として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"chunk_len": True, "overlap": 0})
        with self.assertRaises(ValueError):
            wire.run({"chunk_len": 3, "overlap": False})

    # 型が違う時（float・str・None）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1.5, "3", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"chunk_len": bad, "overlap": 0})

    # 範囲外: chunk_len が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_chunk_len_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"chunk_len": 0, "overlap": 0})

    # 範囲外: overlap が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_overlap_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"chunk_len": 3, "overlap": -1})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"chunk_len": 3, "overlap": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda chunk_len, overlap: True):
            out = wire.run({"chunk_len": 3, "overlap": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"chunk_len": 5, "overlap": 7, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_overlap_check_op")


if __name__ == "__main__":
    unittest.main()
