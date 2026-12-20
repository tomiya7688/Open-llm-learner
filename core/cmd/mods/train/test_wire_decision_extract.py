"""wire_decision_extract の配信 op の試験です。"""

import copy
import unittest

import wire_decision_extract
from wire_decision_extract import OP_NAME, run


# {"責務": "wire_decision_extract.run と OP_NAME の振る舞いを試験する", "処理": "正常系・型誤り・必須欠落・非変更を確かめる", "引数": "なし", "戻り値": "なし", "エラー": "試験の失敗は unittest が報告する", "副作用": "なし", "補足": "外部接続や保存は行わない"}
class WireDecisionExtractTest(unittest.TestCase):
    # 試験の入力として使う行の列と目印です。
    def setUp(self):
        self.lines = ["決定: 来月リリースする", "雑談です", "結論: 案Bで進める"]
        self.markers = ["決定", "結論"]

    # {"責務": "OP_NAME の値を確かめる", "処理": "値が期待の文字列と一致するかを見る", "引数": "なし", "戻り値": "なし", "エラー": "不一致は AssertionError", "副作用": "なし", "補足": "なし"}
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_decision_extract_op")

    # {"責務": "正常な入力で decisions を含む dict が返ることを確かめる", "処理": "目印を含む行だけが入力の順で返るかを見る", "引数": "なし", "戻り値": "なし", "エラー": "不一致は AssertionError", "副作用": "なし", "補足": "なし"}
    def test_normal_call_returns_decisions(self):
        result = run({"lines": self.lines, "markers": self.markers})
        self.assertIsInstance(result, dict)
        self.assertIn("decisions", result)
        self.assertEqual(
            result["decisions"],
            ["決定: 来月リリースする", "結論: 案Bで進める"],
        )

    # {"責務": "dict 以外の入力で TypeError になることを確かめる", "処理": "list を渡して TypeError を期待する", "引数": "なし", "戻り値": "なし", "エラー": "例外が出なければ AssertionError", "副作用": "なし", "補足": "なし"}
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([self.lines, self.markers])

    # {"責務": "lines が無いときに ValueError になることを確かめる", "処理": "markers だけを渡して ValueError を期待する", "引数": "なし", "戻り値": "なし", "エラー": "例外が出なければ AssertionError", "副作用": "なし", "補足": "なし"}
    def test_missing_lines_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"markers": self.markers})

    # {"責務": "入力 dict が変更されないことを確かめる", "処理": "呼び出し前後の複製と比べる", "引数": "なし", "戻り値": "なし", "エラー": "変更があれば AssertionError", "副作用": "なし", "補足": "なし"}
    def test_input_dict_not_mutated(self):
        params = {"lines": self.lines, "markers": self.markers}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
