"""wire_lr_scale（utility_lr_scale_op）の試験。

設計書: docs/design/user-utilities-19.md の W22 節。
実行: cd core/cmd/mods/train && python3 -m unittest test_wire_lr_scale -q
"""

import unittest

from wire_lr_scale import OP_NAME, run


# {"責務": "配信 op の run 関数と OP_NAME の振る舞いを試験する", "処理": "正常値・境界値・不正入力を与え、戻り値と例外の種類を確かめる", "引数": "なし（unittest が起動する）", "戻り値": "なし", "エラー": "期待と違う結果は unittest の失敗として報告される", "補足": "純粋関数の検査は lr_scale_by_batch 側の試験に任せ、ここでは配線の挙動に絞る"}
class TestWireLrScale(unittest.TestCase):

    # 正常系: 基準の2倍のバッチなら学習率も2倍になる
    def test_double_batch_doubles_lr(self):
        self.assertEqual(run({"base_lr": 0.1, "base_batch": 8, "new_batch": 16}), {"lr": 0.2})

    # 正常系: 同じバッチなら学習率は変わらない
    def test_same_batch_keeps_lr(self):
        self.assertEqual(run({"base_lr": 0.5, "base_batch": 4, "new_batch": 4}), {"lr": 0.5})

    # 正常系: バッチが半分なら学習率も半分になる
    def test_half_batch_halves_lr(self):
        self.assertAlmostEqual(run({"base_lr": 0.4, "base_batch": 8, "new_batch": 4})["lr"], 0.2)

    # 正常系: 戻り値は {"lr": float} の1キーだけを持つ dict
    def test_result_is_single_lr_dict(self):
        result = run({"base_lr": 1, "base_batch": 2, "new_batch": 3})
        self.assertEqual(list(result.keys()), ["lr"])
        self.assertIsInstance(result["lr"], float)

    # 正常系: OP_NAME は設計書の名前と一致する
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_lr_scale_op")

    # 異常系: 必須キーが無ければ KeyError
    def test_missing_key_raises_key_error(self):
        with self.assertRaises(KeyError):
            run({"base_lr": 0.1, "base_batch": 8})

    # 異常系: base_batch が 0 なら ValueError をそのまま伝える
    def test_zero_base_batch_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"base_lr": 0.1, "base_batch": 0, "new_batch": 8})

    # 異常系: 学習率が文字列なら TypeError をそのまま伝える
    def test_string_lr_raises_type_error(self):
        with self.assertRaises(TypeError):
            run({"base_lr": "0.1", "base_batch": 8, "new_batch": 16})

    # 異常系: params が dict でなければ TypeError
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([("base_lr", 0.1)])

    # 異常系: 学習率が NaN なら ValueError
    def test_nan_lr_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"base_lr": float("nan"), "base_batch": 8, "new_batch": 16})

    # 異常系: 入力の dict は変更されない
    def test_input_not_mutated(self):
        params = {"base_lr": 0.1, "base_batch": 8, "new_batch": 16}
        before = dict(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
