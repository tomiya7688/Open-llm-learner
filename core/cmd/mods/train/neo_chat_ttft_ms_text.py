# 判断: 純粋関数。副作用なし。
from decimal import ROUND_HALF_UP, Decimal


# {"責務":"最初の応答までの時間をミリ秒から「N.N 秒」の表示文字列にする","処理":"型と範囲を検査し、ミリ秒を秒に直して小数第 1 位で四捨五入し、「秒」を付ける","引数":{"ms":"最初の応答までの時間（int、ミリ秒、0 以上）"},"戻り値":"「N.N 秒」形式の str","エラー":{"TypeError":"ms が int でない（bool を含む）","ValueError":"ms が負"},"副作用":"なし"}
def neo_chat_ttft_ms_text(ms: int) -> str:
    # bool は int の一種なので先に拒否する
    if isinstance(ms, bool) or not isinstance(ms, int):
        raise TypeError("ms は int で指定してください")
    # 時間は負にならないため、負は仕様外として弾く
    if ms < 0:
        raise ValueError("ms は 0 以上である必要があります")
    # 浮動小数の誤差を避けるため Decimal で割り、小数第 1 位を四捨五入（半分は切り上げ）する
    seconds = (Decimal(ms) / Decimal(1000)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"{seconds} 秒"
