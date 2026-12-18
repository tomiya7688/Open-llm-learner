# 判断: 純粋関数。副作用なし。
# 補足: パラメータ数は 100 万単位（M）と 10 億単位（B）の表示にし、小数第1位は .5 を切り上げる（組み込みの round は偶数丸めのため使わない）。bool は int として扱わず TypeError とする。
from decimal import Decimal, ROUND_HALF_UP

# {"責務":"パラメータ数を「N.N M」か「N.N B」の表示文字列にする","処理":"型を確かめ、1 以上か確かめ、10 億以上なら B、他は M にし、小数第1位を .5 切り上げで丸める","引数":{"params":"パラメータ数。1 以上の int（bool 不可）"},"戻り値":"「1.5 M」「7.0 B」の形の文字列","エラー":"params が int でない（bool を含む）時は TypeError、1 未満の時は ValueError"}
def neo_model_param_text(params: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(params, bool) or not isinstance(params, int):
        raise TypeError("params は int で指定してください")
    if params < 1:
        raise ValueError("params は 1 以上で指定してください")

    # 10 億以上は B、それ未満は M の単位で表す
    if params >= 1_000_000_000:
        value, unit = Decimal(params) / Decimal(1_000_000_000), "B"
    else:
        value, unit = Decimal(params) / Decimal(1_000_000), "M"
    # 小数第1位へ .5 切り上げで丸める
    rounded = value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"{rounded} {unit}"
