# 判断: 未指定や int 以外、bool は TypeError、1 未満は ValueError とする。1 億以上は「億」、1 万以上は「万」、それ未満は桁区切りと「個」で表す。小数は1桁に四捨五入（.5 は切り上げ）し、末尾の .0 は落とす。境界付近で四捨五入により桁が繰り上がる場合は、選んだ単位のまま表示する。
from decimal import Decimal, ROUND_HALF_UP

# 1 億（単位「億」の割り数）
_OKU = 100_000_000
# 1 万（単位「万」の割り数）
_MAN = 10_000


# {"責務": "パラメータ数を「1.2 億」「850 万」「3,400 個」の日本語表記にする", "処理": "型と範囲を検査し、値に応じて単位（億・万・個）を選んで割り、小数1桁に四捨五入して末尾の 0 を落とす", "引数": {"count": "パラメータ数。1 以上の int（bool は不可）"}, "戻り値": "日本語の表記文字列", "エラー": {"TypeError": "count が int でない、または bool", "ValueError": "count が 1 未満"}}
def param_count_text(count: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    _check_count_type(count)
    # 値の範囲を確認する（パラメータ数は 1 以上）
    if count < 1:
        raise ValueError("count は 1 以上である必要があります")
    # 1 億以上は「億」で表す
    if count >= _OKU:
        return f"{_scaled_text(count, _OKU)} 億"
    # 1 万以上は「万」で表す
    if count >= _MAN:
        return f"{_scaled_text(count, _MAN)} 万"
    # それ未満は桁区切りと「個」で表す
    return f"{count:,} 個"


# {"責務": "整数を単位で割った値を、小数1桁の桁区切り文字列にする", "処理": "Decimal で小数1桁に四捨五入（.5 は切り上げ）し、桁区切りを付けて、末尾が .0 なら取り除く", "引数": {"count": "割られる整数（1 以上）", "unit": "割る単位（1 万または 1 億）"}, "戻り値": "桁区切りの数字文字列（単位は含まない）", "エラー": {"TypeError": "なし（呼び出し元で検査済み）", "ValueError": "なし"}}
def _scaled_text(count: int, unit: int) -> str:
    # 二進の誤差を避けるため Decimal で割って四捨五入する
    scaled = (Decimal(count) / Decimal(unit)).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
    text = f"{scaled:,.1f}"
    # 末尾の .0 は落として「1 億」「850 万」の形にする
    if text.endswith(".0"):
        text = text[:-2]
    return text


# {"責務": "count の型が int（bool を除く）であることを確認する", "処理": "bool と int 以外を TypeError で弾く", "引数": {"value": "検査する値"}, "戻り値": "なし（不正なら例外を送出する）", "エラー": {"TypeError": "int でない、または bool"}}
def _check_count_type(value: object) -> None:
    # bool は int の派生型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("count は int で指定してください")
