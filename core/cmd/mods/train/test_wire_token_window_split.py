# wire_token_window_split.run の単体試験（unittest）。
# 正常系・型の誤り・キー欠落・入力の不変を確かめる。

import copy
import unittest

from token_window_split import split_token_windows
from wire_token_window_split import OP_NAME, run


# {"責務":{"WireTokenWindowSplitTest":"run の正常系と異常系を試験する"},
#  "処理":["正常系で split_token_windows の結果と一致するか確かめる","dict でない入力で TypeError を確かめる","キー欠落で ValueError を確かめる","params が変わらないことを確かめる"],
#  "引数":{},
#  "戻り値":"unittest の試験結果",
#  "副作用":"なし（試験の中で外部へ通信・保存をしない）",
#  "エラー":"試験が失敗した時は unittest が報告する",
#  "補足":"試験は 4 件以上の観点を持つ"}
class WireTokenWindowSplitTest(unittest.TestCase):

    # 正常系: 戻り値が split_token_windows の結果と一致する
    def test_run_returns_windows_matching_split_token_windows(self):
        params = {"token_ids": [1, 2, 3, 4, 5, 6, 7], "window": 3, "stride": 2}
        expected = split_token_windows([1, 2, 3, 4, 5, 6, 7], 3, 2)
        self.assertEqual(run(params), {"windows": expected})
        self.assertEqual(OP_NAME, "utility_token_window_split_op")

    # dict でない入力は TypeError にする
    def test_run_rejects_non_dict_params(self):
        with self.assertRaises(TypeError):
            run([1, 2, 3])
        with self.assertRaises(TypeError):
            run("token_ids")

    # 必要なキーが欠けていれば ValueError にする
    def test_run_rejects_missing_keys(self):
        with self.assertRaises(ValueError):
            run({"window": 3, "stride": 1})
        with self.assertRaises(ValueError):
            run({"token_ids": [1, 2], "stride": 1})
        with self.assertRaises(ValueError):
            run({"token_ids": [1, 2], "window": 2})

    # params と入力の token_ids は変更されない
    def test_run_does_not_mutate_params(self):
        params = {"token_ids": [10, 20, 30, 40], "window": 2, "stride": 1}
        original = copy.deepcopy(params)
        result = run(params)
        self.assertEqual(params, original)
        self.assertEqual(result["windows"], [[10, 20], [20, 30], [30, 40]])


if __name__ == "__main__":
    unittest.main()
