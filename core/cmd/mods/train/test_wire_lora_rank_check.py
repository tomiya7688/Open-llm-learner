# wire_lora_rank_check の試験（unittest）。範囲内・範囲外（両端を含む境界）、範囲外の問題の報告、必須キー欠落、型違い（bool・文字列・float）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_lora_rank_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（1 と 256 を含む）の rank で ok が True になることを確かめる","範囲外（0 と 257）の rank で ok が False と問題の一覧になることを確かめる","rank が必須で、省略時と空の params で ValueError になることを確かめる","型が違う時（bool・文字列・float・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_lora_rank_check as wire


class TestWireLoraRankCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲の下端 1 は ok が True で problems が空になる
    def test_run_accepts_lower_bound(self):
        result = wire.run({"rank": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲の上端 256 は ok が True で problems が空になる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"rank": 256})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲内の代表値（8）は ok が True になる
    def test_run_accepts_typical_rank(self):
        result = wire.run({"rank": 8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 は下端の一つ外なので ok が False で問題が一件になる
    def test_run_rejects_below_lower_bound(self):
        result = wire.run({"rank": 0})
        self.assertEqual(result, {"ok": False, "problems": ["ランクの範囲外"]})

    # 範囲外: 負の値も範囲外として ok が False になる
    def test_run_rejects_negative_rank(self):
        result = wire.run({"rank": -4})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["ランクの範囲外"])

    # 範囲外: 257 は上端の一つ外なので ok が False になる
    def test_run_rejects_above_upper_bound(self):
        result = wire.run({"rank": 257})
        self.assertEqual(result, {"ok": False, "problems": ["ランクの範囲外"]})

    # 必須キー（rank）が無い時は ValueError にする
    def test_run_missing_rank_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 8})

    # 省略: params を省略すると空の dict とみなされ、rank が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: bool は int として扱わず ValueError にする（True を 1 とみなさない）
    def test_run_bool_rank_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rank": bad})

    # 型違い: 文字列・float・None は ValueError にする
    def test_run_wrong_type_rank_raises_value_error(self):
        for bad in ("8", 8.0, None, [8]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rank": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"rank": 8}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda rank: True):
            out = wire.run({"rank": 8})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"rank": 8, "extra": "keep"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_lora_rank_check_op")


if __name__ == "__main__":
    unittest.main()
