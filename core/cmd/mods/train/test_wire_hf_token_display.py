# 判断: 純粋関数の配線の試験。副作用なし。
# wire_hf_token_display.run の正常系・型エラー・キー欠落・非破壊を確かめる。

import copy
import unittest

from hf_token_display import neo_hf_token_display
from wire_hf_token_display import OP_NAME, run


class TestWireHfTokenDisplay(unittest.TestCase):
    # 正常系: display が neo_hf_token_display の結果と一致する（長いトークン）
    def test_display_matches_neo_hf_token_display(self):
        token = "hf_abcdefghijklmnop1234"
        result = run({"token": token})
        self.assertEqual(result, {"display": neo_hf_token_display(token)})
        self.assertNotIn(token, result["display"])

    # 正常系: 空文字と None はそれぞれ neo_hf_token_display と同じ「未設定」
    def test_empty_and_none_match_unset_label(self):
        self.assertEqual(run({"token": ""}), {"display": neo_hf_token_display("")})
        self.assertEqual(run({"token": None}), {"display": "未設定"})

    # 型エラー: dict 以外の入力は TypeError
    def test_non_dict_params_raises_type_error(self):
        for bad in ["hf_abcdefgh", None, ["token"], 123]:
            with self.subTest(params=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # キー欠落: token キーが無ければ ValueError
    def test_missing_token_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})
        with self.assertRaises(ValueError):
            run({"other": "x"})

    # 非破壊: 呼び出し後も params の内容と個数は変わらない
    def test_params_are_not_mutated(self):
        params = {"token": "hf_abcdefghijklmnop1234", "extra": 1}
        snapshot = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, snapshot)

    # 補足: OP_NAME の値を固定して運用側の識別子が変わらないことを確かめる
    def test_op_name_is_fixed(self):
        self.assertEqual(OP_NAME, "utility_hf_token_display_op")


if __name__ == "__main__":
    unittest.main()
