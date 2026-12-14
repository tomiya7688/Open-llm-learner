# 安全な式の計算（U1918）。eval と ast を使わず、数・四則演算・べき乗・括弧・符号だけを
# 自前の再帰下降の構文解析で評価する。標準ライブラリのみ。
# {"責務":{"module":"電卓の式（文字列）を安全に評価して float を返す"},
#  "処理":["_tokenize: 式を数・演算子・括弧の列に分ける（それ以外の文字は拒否）","_Parser: 文法どおりに構文解析して同時に計算する","evaluate: 型・長さ・空を検査してから解析と計算を行う"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math

MAX_LEN = 500      # 式の最大文字数（これを超えると拒否する）
MAX_DEPTH = 100    # 括弧・符号・べき乗の入れ子の最大の深さ（超えると拒否する）
_DIGITS = "0123456789"  # 数として認める文字（ASCII の数字だけ）
_SPACES = " \t\r\n"     # 空白として読み飛ばす文字


# {"責務":{"_finite":"計算結果が有限（inf と nan でない）ことを確かめる"},
#  "引数":{"value":"計算結果の数"},"戻り値":"同じ数（有限のとき）",
#  "エラー":"有限でない場合は ValueError"}
def _finite(value):
    # 桁あふれ（inf）や不正値（nan）はここで弾く
    if not math.isfinite(value):
        raise ValueError("結果が有限の値になりません")
    return value


# {"責務":{"_tokenize":"式を数・演算子・括弧の列に分ける。それ以外の文字は拒否する"},
#  "引数":{"expr":"式の文字列（長さは検査済み）"},
#  "戻り値":"[(種類, 値)] の列。種類は num・op・lp（左括弧）・rp（右括弧）",
#  "エラー":"未対応の文字・数の形が不正な場合は ValueError",
#  "補足":"数は 12・1.5・.5・3. の形だけを認める。名前・関数呼び出し・e 表記は未対応"}
def _tokenize(expr):
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c in _SPACES:
            i += 1
        elif c in _DIGITS or c == ".":
            # 整数部、任意の小数点、小数部の順に読む
            j = i
            while j < n and expr[j] in _DIGITS:
                j += 1
            if j < n and expr[j] == ".":
                j += 1
                while j < n and expr[j] in _DIGITS:
                    j += 1
            text = expr[i:j]
            if text == ".":
                # 数字を一つも含まない「.」だけは数ではない
                raise ValueError("数の形が正しくありません")
            tokens.append(("num", _finite(float(text))))
            i = j
        elif c == "*":
            # ** と * を区別する
            if i + 1 < n and expr[i + 1] == "*":
                tokens.append(("op", "**"))
                i += 2
            else:
                tokens.append(("op", "*"))
                i += 1
        elif c in "+-/":
            tokens.append(("op", c))
            i += 1
        elif c == "(":
            tokens.append(("lp", c))
            i += 1
        elif c == ")":
            tokens.append(("rp", c))
            i += 1
        else:
            raise ValueError("未対応の文字が含まれています")
    return tokens


# {"責務":{"_Parser":"トークン列を文法どおりに読み、計算しながら値を求める再帰下降の構文解析器"},
#  "文法":["expr := term (('+'|'-') term)*","term := unary (('*'|'/') unary)*","unary := ('+'|'-') unary | power","power := atom ('**' unary)?","atom := num | '(' expr ')'"],
#  "フィールド":{"_tokens":"トークン列","_pos":"次に読む位置","_depth":"入れ子の現在の深さ"},
#  "副作用":{"状態":"解析の位置と深さを内部に持つ（インスタンスごとに使い捨て）"},
#  "エラー":"文法に合わない式・入れ子が深すぎる式は ValueError"}
class _Parser:
    # {"責務":{"__init__":"トークン列を受け取り、解析の位置を先頭にする"},"引数":{"tokens":"_tokenize の戻り値"}}
    def __init__(self, tokens):
        self._tokens = tokens
        self._pos = 0
        self._depth = 0

    # {"責務":{"_peek":"次のトークンを読む（位置は進めない）"},"戻り値":"(種類, 値) か、終わりなら None"}
    def _peek(self):
        return self._tokens[self._pos] if self._pos < len(self._tokens) else None

    # {"責務":{"_next":"次のトークンを一つ読んで位置を進める"},"戻り値":"(種類, 値) か、終わりなら None"}
    def _next(self):
        tok = self._peek()
        self._pos += 1
        return tok

    # {"責務":{"_is_op":"次のトークンが指定の演算子のどれかか調べる"},"引数":{"ops":"演算子の文字列の並び"},"戻り値":"真偽値"}
    def _is_op(self, *ops):
        tok = self._peek()
        return tok is not None and tok[0] == "op" and tok[1] in ops

    # {"責務":{"_enter":"入れ子の深さを一つ増やし、上限を超えたら拒否する"},"エラー":"深さが MAX_DEPTH を超えると ValueError"}
    def _enter(self):
        self._depth += 1
        if self._depth > MAX_DEPTH:
            raise ValueError("式の入れ子が深すぎます")

    # {"責務":{"_leave":"入れ子の深さを一つ戻す"}}
    def _leave(self):
        self._depth -= 1

    # {"責務":{"parse":"式全体を読み、余りのトークンがないことを確かめて値を返す"},"戻り値":"計算結果の数",
    #  "エラー":"文法に合わない・余分なトークンがある場合は ValueError"}
    def parse(self):
        value = self._expr()
        if self._peek() is not None:
            # 右括弧の余りなどは括弧の不一致として扱う
            raise ValueError("式の読み取りが途中で終わりません（括弧の不一致の可能性）")
        return value

    # {"責務":{"_expr":"加算と減算を左から計算する"},"戻り値":"計算結果の数"}
    def _expr(self):
        value = self._term()
        while self._is_op("+", "-"):
            op = self._next()[1]
            rhs = self._term()
            value = _finite(value + rhs if op == "+" else value - rhs)
        return value

    # {"責務":{"_term":"乗算と除算を左から計算する。0 での割り算は拒否する"},"戻り値":"計算結果の数",
    #  "エラー":"0 で割る場合は ValueError"}
    def _term(self):
        value = self._unary()
        while self._is_op("*", "/"):
            op = self._next()[1]
            rhs = self._unary()
            if op == "*":
                value = _finite(value * rhs)
            else:
                if rhs == 0:
                    raise ValueError("0 で割ることはできません")
                value = _finite(value / rhs)
        return value

    # {"責務":{"_unary":"前置の符号を読む。符号は累乗より弱く結びつく（-2**2 は -4）"},"戻り値":"計算結果の数",
    #  "エラー":"入れ子が深すぎる場合は ValueError"}
    def _unary(self):
        self._enter()
        try:
            if self._is_op("+", "-"):
                op = self._next()[1]
                value = self._unary()
                return -value if op == "-" else value
            return self._power()
        finally:
            self._leave()

    # {"責務":{"_power":"べき乗を右から結合して計算する（2**3**2 は 2**(3**2)）"},"戻り値":"計算結果の数",
    #  "エラー":"べき乗が計算できない（0 の負の乗など・桁あふれ）場合は ValueError"}
    def _power(self):
        base = self._atom()
        if self._is_op("**"):
            self._next()
            exponent = self._unary()
            try:
                value = math.pow(base, exponent)
            except (ValueError, OverflowError):
                raise ValueError("べき乗の結果が計算できません") from None
            return _finite(value)
        return base

    # {"責務":{"_atom":"数、または括弧で囲んだ式を一つ読む"},"戻り値":"計算結果の数",
    #  "エラー":"数でも括弧でもない・括弧が閉じていない場合は ValueError"}
    def _atom(self):
        tok = self._next()
        if tok is None:
            raise ValueError("式が途中で終わっています")
        kind, value = tok
        if kind == "num":
            return value
        if kind == "lp":
            inner = self._expr()
            closing = self._next()
            if closing is None or closing[0] != "rp":
                raise ValueError("括弧が閉じられていません")
            return inner
        raise ValueError("数または括弧が必要です")


# {"責務":{"evaluate":"数・四則演算・べき乗・括弧・符号だけの式を安全に計算して float を返す"},
#  "引数":{"expr":"計算する式の文字列（500 文字以下）"},
#  "戻り値":"計算結果の float",
#  "エラー":{"TypeError":"文字列以外","ValueError":"空・未対応の文字・括弧の不一致・0 での割り算・有限でない結果・500 文字超・文法に合わない式"},
#  "副作用":"なし",
#  "補足":"eval と ast を使わない。名前・関数呼び出し・属性は未対応として拒否する"}
def evaluate(expr):
    if not isinstance(expr, str):
        raise TypeError("式は文字列で指定してください")
    if len(expr) > MAX_LEN:
        raise ValueError(f"式は {MAX_LEN} 文字以内にしてください")
    if expr.strip(_SPACES) == "":
        raise ValueError("式が空です")
    tokens = _tokenize(expr)
    return float(_Parser(tokens).parse())
