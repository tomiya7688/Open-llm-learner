# wire_plateau_check の試験（unittest）。正常系（横ばい・非横ばい）、境界（eps ちょうど・int の eps・末尾だけを見る）、要素数不足、範囲外（n・eps・nan）、必須キー欠落、型違い（bool・float の n・list でない values）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_plateau_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["横ばい（spread が eps 以下）の時に plateau が True になることを確かめる","横ばいでない時に plateau が False になることを確かめる","eps ちょうどの差は横ばいとして扱うことを確かめる","int の eps を受け入れることを確かめる","末尾 n 個だけを見ることを確かめる","要素数が窓幅に足りない時に plateau が False で problems に理由が入ることを確かめる","n・eps・values の範囲外や型違いで ValueError または TypeError になることを確かめる","必須キー（values・n・eps）が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_plateau_check as wire


class TestWirePlateauCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 末尾 n 個の差が 0 で eps が 0 なら横ばいとして plateau が True になる
    def test_run_flat_tail_is_plateau(self):
        result = wire.run({"values": [1, 1, 1], "n": 3, "eps": 0.0})
        self.assertEqual(result, {"plateau": True, "problems": []})

    # 正常系: 末尾の差が eps より大きければ plateau は False になる
    def test_run_rising_tail_is_not_plateau(self):
        result = wire.run({"values": [1, 2, 3], "n": 2, "eps": 0.5})
        self.assertEqual(result, {"plateau": False, "problems": []})

    # 境界: 差が eps ちょうどの時は横ばいとして True になる
    def test_run_spread_equal_to_eps_is_plateau(self):
        result = wire.run({"values": [1.0, 1.5], "n": 2, "eps": 0.5})
        self.assertTrue(result["plateau"])

    # 境界: eps に int を渡しても受け入れ、横ばいを判定する
    def test_run_accepts_int_eps(self):
        result = wire.run({"values": [2, 2], "n": 2, "eps": 0})
        self.assertEqual(result, {"plateau": True, "problems": []})

    # 範囲: 古い値は判定に使わず、末尾 n 個だけで判定する
    def test_run_uses_only_tail_window(self):
        result = wire.run({"values": [9, 1, 1], "n": 2, "eps": 0})
        self.assertEqual(result, {"plateau": True, "problems": []})

    # 範囲外: 要素数が窓幅に足りない時は plateau False と理由の一件を返す
    def test_run_short_values_gives_false_with_problem(self):
        result = wire.run({"values": [1], "n": 3, "eps": 0.0})
        self.assertFalse(result["plateau"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: n が 2 未満は neo 側の ValueError になる
    def test_run_n_below_two_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"values": [1, 1], "n": 1, "eps": 0.0})

    # 範囲外: eps が負は neo 側の ValueError になる
    def test_run_negative_eps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"values": [1, 1], "n": 2, "eps": -0.1})

    # 範囲外: eps が nan や inf の時は neo 側の ValueError になる
    def test_run_non_finite_eps_raises_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"values": [1, 1], "n": 2, "eps": bad})

    # 省略: params を省略すると空の dict とみなされ、values が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（values）が無い時は ValueError にする
    def test_run_missing_values_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"n": 2, "eps": 0.0})

    # 必須キー（n）が無い時は ValueError にする
    def test_run_missing_n_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"values": [1, 1], "eps": 0.0})

    # 必須キー（eps）が無い時は ValueError にする
    def test_run_missing_eps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"values": [1, 1], "n": 2})

    # 型違い: n が bool の時は int の型違いとして ValueError にする
    def test_run_bool_n_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"values": [1, 1], "n": True, "eps": 0.0})

    # 型違い: n が float の時は int の型違いとして ValueError にする
    def test_run_float_n_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"values": [1, 1], "n": 2.0, "eps": 0.0})

    # 型違い: eps が bool の時は float の枠に入らないため ValueError にする
    def test_run_bool_eps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"values": [1, 1], "n": 2, "eps": False})

    # 型違い: values が list でない時は ValueError にする
    def test_run_non_list_values_raises_value_error(self):
        for bad in ((1, 1), "11", None, 3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"values": bad, "n": 2, "eps": 0.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"values": [1, 1], "n": 2, "eps": 0.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 要素の型違いは neo 側の TypeError がそのまま出る（values の要素は数値のみ）
    def test_run_non_number_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run({"values": [1, "x"], "n": 2, "eps": 0.0})

    # 戻り値が dict でない時は {"result": 値} に包む（判定関数の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        def fake(values: list, n: int, eps: float):
            return True

        with mock.patch.object(wire, "_TARGET", fake):
            out = wire.run({"values": [1, 1], "n": 2, "eps": 0.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"values": [1, 2, 2], "n": 2, "eps": 0.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_plateau_check_op")


if __name__ == "__main__":
    unittest.main()
