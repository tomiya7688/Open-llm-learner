# calc_safe（U1918）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"evaluate の正しい計算と、拒否すべき入力の検査を行う"},
#  "処理":["優先順位・括弧・べき乗・小数・符号の計算を確かめる","0 での割り算・名前・空・長すぎる式などを拒否することを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import unittest

from calc_safe import MAX_LEN, evaluate


# {"責務":{"CalcSafeTest":"evaluate の計算結果と拒否の動作を検査する unittest の試験群"}}
class CalcSafeTest(unittest.TestCase):

    # {"責務":{"test_basic_arithmetic":"四則演算の基本の結果を確かめる"}}
    def test_basic_arithmetic(self):
        self.assertEqual(evaluate("1+2"), 3.0)
        self.assertEqual(evaluate("7-10"), -3.0)
        self.assertEqual(evaluate("3*4"), 12.0)
        self.assertEqual(evaluate("9/2"), 4.5)

    # {"責務":{"test_precedence":"乗除が加減より先に計算され、同じ段は左から結合することを確かめる"}}
    def test_precedence(self):
        self.assertEqual(evaluate("2+3*4"), 14.0)
        self.assertEqual(evaluate("2*3+4"), 10.0)
        self.assertEqual(evaluate("10-4-3"), 3.0)
        self.assertEqual(evaluate("8/4/2"), 1.0)

    # {"責務":{"test_parentheses":"括弧が優先して計算されることを確かめる"}}
    def test_parentheses(self):
        self.assertEqual(evaluate("(2+3)*4"), 20.0)
        self.assertEqual(evaluate("((1+2))*(3+4)"), 21.0)
        self.assertEqual(evaluate("(10-(4-1))/3"), 7.0 / 3.0)

    # {"責務":{"test_power":"べき乗が右から結合し、負の指数を扱えることを確かめる"}}
    def test_power(self):
        self.assertEqual(evaluate("2**10"), 1024.0)
        self.assertEqual(evaluate("2**3**2"), 512.0)
        self.assertEqual(evaluate("2**-1"), 0.5)
        self.assertEqual(evaluate("2*3**2"), 18.0)

    # {"責務":{"test_decimal":"小数の数（先頭の . や末尾の . を含む）を扱えることを確かめる"}}
    def test_decimal(self):
        self.assertEqual(evaluate("1.5*4"), 6.0)
        self.assertEqual(evaluate(".5+.25"), 0.75)
        self.assertEqual(evaluate("3."), 3.0)
        self.assertEqual(evaluate("0.1+0.2") - 0.3 < 1e-12, True)

    # {"責務":{"test_sign":"前置の符号が正しく働き、累乗より弱く結びつくことを確かめる"}}
    def test_sign(self):
        self.assertEqual(evaluate("-3+5"), 2.0)
        self.assertEqual(evaluate("--3"), 3.0)
        self.assertEqual(evaluate("+4"), 4.0)
        self.assertEqual(evaluate("-2**2"), -4.0)
        self.assertEqual(evaluate("2*-3"), -6.0)
        self.assertEqual(evaluate("-(1+2)"), -3.0)

    # {"責務":{"test_whitespace":"式の前後や間の空白を読み飛ばすことを確かめる"}}
    def test_whitespace(self):
        self.assertEqual(evaluate(" 1 + 2 "), 3.0)
        self.assertEqual(evaluate("\t( 2 * 3 )\n"), 6.0)

    # {"責務":{"test_result_is_float":"戻り値が常に float であることを確かめる"}}
    def test_result_is_float(self):
        self.assertIsInstance(evaluate("2+2"), float)

    # {"責務":{"test_division_by_zero":"0 での割り算（直接・式の結果が 0 の場合）を拒否することを確かめる"}}
    def test_division_by_zero(self):
        with self.assertRaises(ValueError):
            evaluate("1/0")
        with self.assertRaises(ValueError):
            evaluate("1/(2-2)")
        with self.assertRaises(ValueError):
            evaluate("0/0")

    # {"責務":{"test_zero_power_negative":"0 の負の乗を拒否することを確かめる"}}
    def test_zero_power_negative(self):
        with self.assertRaises(ValueError):
            evaluate("0**-1")

    # {"責務":{"test_names_rejected":"名前（import・変数・組み込み名）や e 表記を拒否することを確かめる"}}
    def test_names_rejected(self):
        for expr in ["import os", "__import__('os')", "abc", "a+1", "1e3", "2 if 1 else 3", "x"]:
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    evaluate(expr)

    # {"責務":{"test_function_call_rejected":"関数呼び出しと属性参照を拒否することを確かめる"}}
    def test_function_call_rejected(self):
        for expr in ["abs(-1)", "(1).real", "2 ** 3 .bit_length()"]:
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    evaluate(expr)

    # {"責務":{"test_empty":"空・空白だけの式を拒否することを確かめる"}}
    def test_empty(self):
        for expr in ["", "   ", "\t\n"]:
            with self.subTest(expr=repr(expr)):
                with self.assertRaises(ValueError):
                    evaluate(expr)

    # {"責務":{"test_too_long":"500 文字ちょうどは通り、501 文字は拒否されることを確かめる"}}
    def test_too_long(self):
        self.assertEqual(MAX_LEN, 500)
        self.assertEqual(evaluate("1" + " " * (MAX_LEN - 1)), 1.0)
        with self.assertRaises(ValueError):
            evaluate("1" + " " * MAX_LEN)
        with self.assertRaises(ValueError):
            evaluate("1+" * 300 + "1")

    # {"責務":{"test_type_error":"文字列以外の入力を TypeError で拒否することを確かめる"}}
    def test_type_error(self):
        for value in [1, None, b"1+1", 1.5, ["1"]]:
            with self.subTest(value=repr(value)):
                with self.assertRaises(TypeError):
                    evaluate(value)

    # {"責務":{"test_unbalanced_parentheses":"括弧の不一致を拒否することを確かめる"}}
    def test_unbalanced_parentheses(self):
        for expr in ["(1+2", "1+2)", "((1)", "()", ")1(", "(1))"]:
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    evaluate(expr)

    # {"責務":{"test_incomplete_or_malformed":"途中で終わる式・演算子が続く式・数が並ぶ式を拒否することを確かめる"}}
    def test_incomplete_or_malformed(self):
        for expr in ["1+", "*2", "1 2", "1+*2", "1//2", "1.2.3", ".", "1..2", "1 2 3"]:
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    evaluate(expr)

    # {"責務":{"test_overflow":"桁あふれで有限でなくなる結果を拒否することを確かめる"}}
    def test_overflow(self):
        with self.assertRaises(ValueError):
            evaluate("9" * 400)
        with self.assertRaises(ValueError):
            evaluate("1" + "0" * 200 + "*1" + "0" * 200)
        with self.assertRaises(ValueError):
            evaluate("10**400")

    # {"責務":{"test_deep_nesting":"入れ子が深すぎる式（括弧・符号）を拒否することを確かめる"}}
    def test_deep_nesting(self):
        with self.assertRaises(ValueError):
            evaluate("(" * 150 + "1" + ")" * 150)
        with self.assertRaises(ValueError):
            evaluate("-" * 150 + "1")

    # {"責務":{"test_non_ascii_digit":"ASCII 以外の数字を拒否することを確かめる"}}
    def test_non_ascii_digit(self):
        with self.assertRaises(ValueError):
            evaluate("٣+1")


if __name__ == "__main__":
    unittest.main()
