"""rule_table_corpus の単体試験。

正常・空の規則・件数の上限・決定性・不正入力を確かめる。
標準ライブラリの unittest だけを使う。
"""

import unittest

from rule_table_corpus import build_rule_corpus


def _rule(rule_id="R1", text="主語の後に読点を打つ", examples=None, counterexamples=None):
    # 試験用の規則を作る。省略時は正例 2 件・反例 1 件の規則を返す。
    return {
        "id": rule_id,
        "text": text,
        "examples": examples if examples is not None else ["彼は、来た。", "私は、行く。"],
        "counterexamples": counterexamples if counterexamples is not None else ["彼は 来た。"],
    }


class BuildRuleCorpusTest(unittest.TestCase):
    # 正常な規則表から、規則の順に例文が 1 行ずつ並ぶことを確かめる。
    def test_正常な規則表から例文の行を作る(self):
        rules = [
            _rule("R1"),
            _rule("R2", text="文末に句点を打つ", examples=["終わる。"], counterexamples=["終わる"]),
        ]
        self.assertEqual(
            build_rule_corpus(rules),
            ["彼は、来た。", "私は、行く。", "終わる。"],
        )

    # 空の規則表からは空の list が返ることを確かめる。
    def test_空の規則表は空のlistになる(self):
        self.assertEqual(build_rule_corpus([]), [])

    # 例文を 0 件に指定すると、どの規則からも行を作らないことを確かめる。
    def test_件数0なら空のlistになる(self):
        self.assertEqual(build_rule_corpus([_rule("R1")], examples_per_rule=0), [])

    # 規則ごとに上限件数までしか取り出さず、例文が少ない規則はその件数だけ使うことを確かめる。
    def test_件数の上限を守る(self):
        rules = [
            _rule("R1", examples=["一。", "二。", "三。", "四。", "五。"]),
            _rule("R2", examples=["六。"]),
        ]
        self.assertEqual(build_rule_corpus(rules), ["一。", "二。", "三。", "六。"])
        self.assertEqual(build_rule_corpus(rules, examples_per_rule=1), ["一。", "六。"])
        self.assertEqual(len(build_rule_corpus(rules, examples_per_rule=10)), 6)

    # 例文の前後の空白は除かれ、反例は行に含まれないことを確かめる。
    def test_例文の空白を除き反例は含めない(self):
        rules = [_rule("R1", examples=["  彼は、来た。  "], counterexamples=["反例の文。"])]
        self.assertEqual(build_rule_corpus(rules), ["彼は、来た。"])

    # 同じ入力を繰り返し渡すと、毎回同じ順序・同じ内容になることを確かめる。
    def test_同じ入力では同じ出力になる(self):
        rules = [_rule("R1"), _rule("R2", examples=["終わる。", "始める。"])]
        first = build_rule_corpus(rules, examples_per_rule=2)
        for _ in range(3):
            self.assertEqual(build_rule_corpus(rules, examples_per_rule=2), first)

    # 引数の規則表とその要素が変更されないことを確かめる。
    def test_引数を変更しない(self):
        rules = [_rule("R1", examples=[" 文。 "])]
        before = repr(rules)
        build_rule_corpus(rules)
        self.assertEqual(repr(rules), before)

    # 規則表の検査に失敗する入力（型の誤り・id の重複・例文の欠落・矛盾）は ValueError になることを確かめる。
    def test_不正な規則表はValueErrorになる(self):
        invalid_rules = [
            "規則",
            None,
            [_rule("R1"), "文字列"],
            [_rule("R1"), _rule("R1", text="別の規則")],
            [_rule("R1", text="")],
            [_rule("R1", examples=[])],
            [_rule("R1", examples=["同じ文。"], counterexamples=["同じ文。"])],
        ]
        for rules in invalid_rules:
            with self.subTest(rules=rules):
                with self.assertRaises(ValueError):
                    build_rule_corpus(rules)

    # examples_per_rule が負の数、bool、int でない値の場合は ValueError になることを確かめる。
    def test_不正な件数はValueErrorになる(self):
        for value in [-1, True, 1.5, "3", None]:
            with self.subTest(examples_per_rule=value):
                with self.assertRaises(ValueError):
                    build_rule_corpus([_rule("R1")], examples_per_rule=value)


if __name__ == "__main__":
    unittest.main()
