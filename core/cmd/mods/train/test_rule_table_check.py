"""rule_table_check の単体試験。

正常・id の重複・空の text・例文の欠落・矛盾・型エラーを確かめる。
標準ライブラリの unittest だけを使う。
"""

import unittest

from rule_table_check import check_rule_table


def _rule(rule_id="R1", text="主語の後に読点を打つ", examples=None, counterexamples=None):
    # 試験用の規則を作る。省略時は正例と反例を 1 件ずつ持つ規則を返す。
    return {
        "id": rule_id,
        "text": text,
        "examples": examples if examples is not None else ["彼は、来た。"],
        "counterexamples": counterexamples if counterexamples is not None else ["彼は 来た。"],
    }


class CheckRuleTableTest(unittest.TestCase):
    # 正常な規則表は ok になり、errors が空であることを確かめる。
    def test_正常な規則表はokになる(self):
        rules = [
            _rule("R1"),
            _rule("R2", text="文末に句点を打つ", examples=["終わる。"], counterexamples=["終わる"]),
        ]
        result = check_rule_table(rules)
        self.assertEqual(result, {"ok": True, "errors": []})

    # 空の規則表は問題なしとして扱うことを確かめる。
    def test_空の規則表はokになる(self):
        self.assertEqual(check_rule_table([]), {"ok": True, "errors": []})

    # id が重複すると、その id を 1 回だけ報告することを確かめる。
    def test_idの重複を検出する(self):
        rules = [_rule("R1"), _rule("R1", text="別の規則")]
        result = check_rule_table(rules)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("重複", result["errors"][0])

    # text が空、または空白だけの場合に検出することを確かめる。
    def test_空のtextを検出する(self):
        for text in ["", "   "]:
            with self.subTest(text=text):
                result = check_rule_table([_rule("R1", text=text)])
                self.assertFalse(result["ok"])
                self.assertTrue(any("text が空" in e for e in result["errors"]))

    # examples または counterexamples が空の list、または欠けている場合に検出することを確かめる。
    def test_例文の欠落を検出する(self):
        result = check_rule_table([_rule("R1", examples=[])])
        self.assertFalse(result["ok"])
        self.assertTrue(any("examples が 0 件" in e for e in result["errors"]))

        rule = _rule("R2")
        del rule["counterexamples"]
        result = check_rule_table([rule])
        self.assertFalse(result["ok"])
        self.assertTrue(any("counterexamples は 1 件以上" in e for e in result["errors"]))

    # 例文の要素が空文字列の場合に検出することを確かめる。
    def test_例文の空要素を検出する(self):
        result = check_rule_table([_rule("R1", examples=["", "文。"])])
        self.assertFalse(result["ok"])
        self.assertTrue(any("1 件目が空" in e for e in result["errors"]))

    # 同じ文が examples と counterexamples の両方にあれば矛盾として検出することを確かめる。
    def test_正例と反例の矛盾を検出する(self):
        rules = [_rule("R1", examples=["同じ文。", "別の文。"], counterexamples=["同じ文。"])]
        result = check_rule_table(rules)
        self.assertFalse(result["ok"])
        self.assertTrue(any("矛盾" in e and "同じ文。" in e for e in result["errors"]))

    # rules が list でない場合と、要素が dict でない場合は ValueError になることを確かめる。
    def test_型エラーはValueErrorになる(self):
        with self.assertRaises(ValueError):
            check_rule_table("規則")
        with self.assertRaises(ValueError):
            check_rule_table(None)
        with self.assertRaises(ValueError):
            check_rule_table([_rule("R1"), "文字列"])


if __name__ == "__main__":
    unittest.main()
