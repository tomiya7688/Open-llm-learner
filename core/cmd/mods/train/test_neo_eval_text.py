# neo_eval_text の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_eval_text import eval_lines


# {"責務":{"EvalLinesTest":"eval_lines の行の形、名前の並び、verdict の確認、不正・空の入力を確かめる"},
#  "処理":["差あり・保留の行の形を確かめる","名前の順を確かめる","空と不正な入力を確かめる"]}
class EvalLinesTest(unittest.TestCase):
    # 正常: 差ありと保留の行が「<名>: <verdict>（<reason>）」になる
    def test_line_format(self):
        judgements = {
            "loss": {"verdict": "差あり", "reason": "差が大きい"},
            "speed": {"verdict": "保留", "reason": "反証も支持もできない"},
        }
        self.assertEqual(eval_lines(judgements), [
            "loss: 差あり（差が大きい）",
            "speed: 保留（反証も支持もできない）",
        ])

    # 正常: 行は名前の順に並ぶ
    def test_sorted_by_name(self):
        judgements = {
            "b": {"verdict": "保留", "reason": "x"},
            "a": {"verdict": "差あり", "reason": "y"},
        }
        self.assertEqual([line.split(":")[0] for line in eval_lines(judgements)], ["a", "b"])

    # 空: 判定が空なら []
    def test_empty_gives_empty_list(self):
        self.assertEqual(eval_lines({}), [])

    # 空: 理由が空文字でも、行は「（）」の形で出る
    def test_empty_reason_is_allowed(self):
        self.assertEqual(eval_lines({"a": {"verdict": "保留", "reason": ""}}), ["a: 保留（）"])

    # 不正: judgements が辞書でなければ TypeError
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            eval_lines([("a", {"verdict": "保留", "reason": "x"})])

    # 不正: 名前が文字列でなければ TypeError
    def test_non_str_name_raises_type_error(self):
        with self.assertRaises(TypeError):
            eval_lines({1: {"verdict": "保留", "reason": "x"}})

    # 不正: 判定が辞書でなければ TypeError
    def test_item_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            eval_lines({"a": "保留"})

    # 不正: verdict が「差あり」「保留」以外なら ValueError
    def test_unknown_verdict_raises_value_error(self):
        with self.assertRaises(ValueError):
            eval_lines({"a": {"verdict": "合格", "reason": "x"}})

    # 不正: reason が無ければ ValueError
    def test_missing_reason_raises_value_error(self):
        with self.assertRaises(ValueError):
            eval_lines({"a": {"verdict": "保留"}})

    # 不正: reason が文字列でなければ TypeError
    def test_non_str_reason_raises_type_error(self):
        with self.assertRaises(TypeError):
            eval_lines({"a": {"verdict": "保留", "reason": 1}})


if __name__ == "__main__":
    unittest.main()
