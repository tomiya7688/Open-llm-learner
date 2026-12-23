# {
#   "責務": "wire_token_window_split の入力型の契約（list 以外は ValueError）を試験で固定する",
#   "処理": "タプル・文字列・None を渡し、いずれも ValueError になることを確かめる。list は正常に分割されることを確かめる",
#   "引数": "なし（unittest が呼び出す）",
#   "戻り値": "なし",
#   "副作用": "なし",
#   "エラー": "契約と違う時は試験が失敗する",
#   "補足": "B102 で list 以外を ValueError にした。タプルも list 以外として扱う（呼び出し側は list を渡す）"
# }
import unittest

import wire_token_window_split


class TokenWindowSplitContractTest(unittest.TestCase):
    # {
    #   "責務": "list の入力は正常に分割されることを確かめる",
    #   "処理": "[1,2,3] を window=2 stride=1 で分割する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "分割できない時は試験が失敗する",
    #   "補足": "正常系の基準"
    # }
    def test_list_input_splits(self):
        out = wire_token_window_split.run({"token_ids": [1, 2, 3], "window": 2, "stride": 1})
        self.assertIn("windows", out)

    # {
    #   "責務": "タプルの入力は ValueError になることを確かめる",
    #   "処理": "(1,2,3) を渡し ValueError を期待する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "TypeError などになると試験が失敗する",
    #   "補足": "契約: 整数のリストだけを受け付ける"
    # }
    def test_tuple_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_token_window_split.run({"token_ids": (1, 2, 3), "window": 2, "stride": 1})

    # {
    #   "責務": "文字列の入力は ValueError になることを確かめる",
    #   "処理": "\"abc\" を渡し ValueError を期待する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "TypeError などになると試験が失敗する",
    #   "補足": "B102 の回帰試験"
    # }
    def test_str_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_token_window_split.run({"token_ids": "abc", "window": 2, "stride": 1})

    # {
    #   "責務": "None の入力は ValueError になることを確かめる",
    #   "処理": "None を渡し ValueError を期待する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "別の例外になると試験が失敗する",
    #   "補足": "必須キーがあり値が None の場合の契約"
    # }
    def test_none_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_token_window_split.run({"token_ids": None, "window": 2, "stride": 1})


if __name__ == "__main__":
    unittest.main()
