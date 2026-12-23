# wire_handoff_needed_check の試験（unittest）。基準未満・基準ちょうど・基準超過、負の値、必須キー欠落、型違い（bool・float・str）、params の型違い（list・None・省略）、非 dict の結果の包み、余分なキーの無視、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_handoff_needed_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["基準未満で ok が True になることを確かめる","基準ちょうどと基準超過で ok が False と「引き継ぎが必要」になることを確かめる","負の値は neo 側の ValueError になることを確かめる","必須キー（used）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーは無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_handoff_needed_check as wire


class TestWireHandoffNeededCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 基準未満（0）なら ok が True で problems は空
    def test_run_ok_when_usage_is_zero(self):
        self.assertEqual(wire.run({"used": 0}), {"ok": True, "problems": []})

    # 境界: 基準の一つ手前（149999）は ok が True のまま
    def test_run_ok_just_below_threshold(self):
        self.assertEqual(wire.run({"used": 149999}), {"ok": True, "problems": []})

    # 境界: 基準ちょうど（150000）で ok が False と「引き継ぎが必要」になる
    def test_run_not_ok_at_threshold(self):
        self.assertEqual(
            wire.run({"used": 150000}),
            {"ok": False, "problems": ["引き継ぎが必要"]},
        )

    # 範囲外: 基準を超えた値でも同じ「引き継ぎが必要」になる
    def test_run_not_ok_above_threshold(self):
        self.assertEqual(
            wire.run({"used": 200000}),
            {"ok": False, "problems": ["引き継ぎが必要"]},
        )

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_used_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"used": -1})

    # 省略: params を省略すると空の dict とみなされ、used が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（used）が無い時は ValueError にする
    def test_run_missing_used_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 型が違う時（bool）は、整数として扱わず ValueError にする
    def test_run_bool_used_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"used": bad})

    # 型が違う時（float・str・None）は ValueError にする
    def test_run_wrong_type_used_raises_value_error(self):
        for bad in (1.0, "100", None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"used": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"used": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda used: True):
            out = wire.run({"used": 1})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、used だけで判定される
    def test_run_ignores_extra_keys(self):
        self.assertEqual(
            wire.run({"used": 10, "extra": "x"}),
            {"ok": True, "problems": []},
        )

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"used": 150000}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_handoff_needed_check_op")


if __name__ == "__main__":
    unittest.main()
