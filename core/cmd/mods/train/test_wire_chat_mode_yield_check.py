# wire_chat_mode_yield_check の試験（unittest）。正常系（学習要求中の full と争う、争わない方式）、範囲外（mode の不明な値）、必須キー欠落、型違い（str・bool・int）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_mode_yield_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["学習が要求中で full の時に ok が False になり、problems に「学習と争う」が一件入ることを確かめる","学習が要求中でない時や full 以外の方式は ok になることを確かめる","mode が 3 方式以外の時に neo 側の ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool・int を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_mode_yield_check as wire


class TestWireChatModeYieldCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 学習が要求中で full の時は争うので ok が False になり、「学習と争う」が一件入る
    def test_run_reports_problem_when_full_and_training(self):
        result = wire.run({"mode": "full", "training_requested": True})
        self.assertEqual(result, {"ok": False, "problems": ["学習と争う"]})

    # 正常系: 学習が要求中でなければ full でも ok になり、problems は空になる
    def test_run_returns_ok_when_training_not_requested(self):
        result = wire.run({"mode": "full", "training_requested": False})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 学習が要求中でも light と balanced は争わないので ok になる
    def test_run_returns_ok_for_light_and_balanced_when_training(self):
        for mode in ("light", "balanced"):
            with self.subTest(mode=mode):
                result = wire.run({"mode": mode, "training_requested": True})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 学習が要求中でない light は ok になる
    def test_run_returns_ok_for_light_without_training(self):
        result = wire.run({"mode": "light", "training_requested": False})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 3 方式以外の mode は neo 側の ValueError がそのまま出る
    def test_run_unknown_mode_raises_value_error(self):
        for bad in ("turbo", "", "FULL", "Full"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mode": bad, "training_requested": True})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（mode）が無い時は ValueError にする
    def test_run_missing_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"training_requested": True})

    # 必須キー（training_requested）が無い時は ValueError にする
    def test_run_missing_training_requested_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"mode": "full"})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"mode": "full", "training": True})

    # mode の型が str でない時は ValueError にする
    def test_run_mode_wrong_type_raises_value_error(self):
        for bad in (1, None, ["full"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mode": bad, "training_requested": True})

    # training_requested の型が bool でない時は ValueError にする（1 や 0 も型違い）
    def test_run_training_requested_wrong_type_raises_value_error(self):
        for bad in ("yes", 1, 0, None, ["x"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mode": "full", "training_requested": bad})

    # bool は int の部分型だが、mode（str）に True を渡すのは型違いとして ValueError にする
    def test_run_bool_as_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"mode": True, "training_requested": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["full", True])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda mode, training_requested: True):
            result = wire.run({"mode": "light", "training_requested": False})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"mode": "full", "training_requested": True}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_mode_yield_check_op")


if __name__ == "__main__":
    unittest.main()
