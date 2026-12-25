"""仕訳の貸借一致を検査する純粋な関数を置く（P937）。

外部への接続や状態の保存はしない。入力と出力だけで決まる。
"""

from decimal import Decimal, InvalidOperation, localcontext
from typing import Any

# 有効な側の名前。これ以外の側は ValueError にする。
_VALID_SIDES = ("debit", "credit")

# 金額の合計で使う有効桁数。通常の入力では丸めが起きない十分な桁数にする。
_PRECISION = 100


# {"責務":"1行の金額を Decimal に変換し、負数・NaN・無限大・不正な値を弾く","処理":["bool を先に弾く","int と str と float を文字列経由で Decimal にする","解析できない値は ValueError にする","NaN・無限大・負数は ValueError にする"],"引数":{"amount":"金額。文字列・整数・小数のいずれか","行番号":"エラー文に入れる行の番号（1始まり）"},"戻り値":"検証済みの Decimal","エラー":"bool・解析不能・NaN・無限大・負数の時は ValueError"}
def _parse_amount(amount: Any, line_no: int) -> Decimal:
    # bool は int の仲間だが、金額としては受け付けない。
    if isinstance(amount, bool):
        raise ValueError(f"{line_no}行目の金額が真偽値です。数値を指定してください。")
    if not isinstance(amount, (int, float, str)):
        raise ValueError(f"{line_no}行目の金額を解析できません。")
    try:
        # float は repr 経由で文字列にし、二進小数の誤差を持ち込まない。
        value = Decimal(str(amount).strip())
    except (InvalidOperation, ValueError):
        raise ValueError(f"{line_no}行目の金額を解析できません: {amount!r}")
    if value.is_nan():
        raise ValueError(f"{line_no}行目の金額が NaN です。")
    if not value.is_finite():
        raise ValueError(f"{line_no}行目の金額が無限大です。")
    if value < 0:
        raise ValueError(f"{line_no}行目の金額が負数です。0以上を指定してください。")
    return value


# {"責務":"1行の側（借方・貸方）を検証して返す","処理":["値が文字列であることを確かめる","debit か credit のどちらかであることを確かめる"],"引数":{"side":"側の名前","行番号":"エラー文に入れる行の番号（1始まり）"},"戻り値":"検証済みの側の文字列","エラー":"文字列でない・debit/credit 以外の時は ValueError"}
def _check_side(side: Any, line_no: int) -> str:
    if not isinstance(side, str) or side not in _VALID_SIDES:
        raise ValueError(
            f"{line_no}行目の側が不正です: {side!r}。'debit' か 'credit' を指定してください。"
        )
    return side


# {"責務":"仕訳行の借方と貸方の合計を Decimal で求め、一致を判定する","処理":["lines が list であることを確かめる","空でないことを確かめる","各行が dict であることを確かめる","側と金額を検証して、側ごとに Decimal で合計する","借方合計と貸方合計の差を求め、一致を判定する"],"引数":{"lines":"仕訳行の list。各要素は {\"side\": \"debit\" か \"credit\", \"amount\": 数値または数値の文字列}"},"戻り値":"{\"debit_total\": 借方合計の文字列, \"credit_total\": 貸方合計の文字列, \"balanced\": 一致すれば true, \"difference\": 借方合計から貸方合計を引いた差の文字列}","エラー":"lines が list でない・行が dict でない時は TypeError。空・側の不正・金額の不正の時は ValueError"}
def check_balance(lines: list[dict[str, Any]]) -> dict[str, Any]:
    if not isinstance(lines, list):
        raise TypeError("lines は list で指定してください。")
    if len(lines) == 0:
        raise ValueError("仕訳の行が空です。1行以上を指定してください。")

    debit_total = Decimal("0")
    credit_total = Decimal("0")
    # 精度を上げた局所コンテキストで合計し、桁の丸めを避ける。
    with localcontext() as ctx:
        ctx.prec = _PRECISION
        for index, line in enumerate(lines, start=1):
            if not isinstance(line, dict):
                raise TypeError(f"{index}行目は dict で指定してください。")
            if "side" not in line or "amount" not in line:
                raise ValueError(f"{index}行目に side か amount がありません。")
            side = _check_side(line["side"], index)
            amount = _parse_amount(line["amount"], index)
            if side == "debit":
                debit_total += amount
            else:
                credit_total += amount
        difference = debit_total - credit_total

    return {
        "debit_total": str(debit_total),
        "credit_total": str(credit_total),
        "balanced": difference == 0,
        "difference": str(difference),
    }
