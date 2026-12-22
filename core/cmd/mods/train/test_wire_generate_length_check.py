# wire_generate_length_check の試験（unittest）。正常系（上限以下・上限ちょうど・上限超過）、範囲外（値が 1 未満）、必須キー欠落、型違い（bool・文字列・小数）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_generate_length_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下の時に ok が True で problems が空になることを確かめる","上限ちょうどの時に ok が True になることを確かめる","上限を超えた時に ok が False で「生成長が上限超過」が入ることを確かめる","値が 1 未満の時に neo 側の ValueError になることを確かめる","必須キー（gen_len・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","neo の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_generate_length_check as wire


class TestWireGenerateLengthCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 生成長が上限より小さければ ok が True で problems が空
    def test_run_ok_when_below_limit(self):
        result = wire.run({"gen_len": 3, "limit": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 生成長が上限ちょうどなら ok が True（上限以下として扱う）
    def test_run_ok_when_equal_to_limit(self):
        result = wire.run({"gen_len": 10, "limit": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 生成長が上限を超えれば ok が False で「生成長が上限超過」が入る
    def test_run_reports_over_limit(self):
        result = wire.run({"gen_len": 11, "limit": 10})
        self.assertEqual(result, {"ok": False, "problems": ["生成長が上限超過"]})

    # 範囲外: gen_len が 1 未満なら neo 側の ValueError がそのまま出る
    def test_run_gen_len_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"gen_len": 0, "limit": 10})

    # 範囲外: limit が 1 未満なら neo 側の ValueError がそのまま出る
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"gen_len": 1, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（gen_len）が無い時は ValueError にする
    def test_run_missing_gen_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 10})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"gen_len": 5})

    # 型が違う時（bool・文字列・小数）は ValueError にする（bool は int として扱わない）
    def test_run_wrong_type_raises_value_error(self):
        bad_values = (True, False, "5", 2.5, None)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"gen_len": bad, "limit": 10})
                with self.assertRaises(ValueError):
                    wire.run({"gen_len": 5, "limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([5, 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda gen_len, limit: True):
            out = wire.run({"gen_len": 1, "limit": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"gen_len": 11, "limit": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_generate_length_check_op")


if __name__ == "__main__":
    unittest.main()
