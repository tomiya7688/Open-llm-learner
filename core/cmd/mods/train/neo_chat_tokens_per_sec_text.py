# 判断: 純粋関数。副作用なし。
import math


# {"責務": "生成の速さを表示文にする", "処理": "型・NaN・無限大・負の値を検査し、小数1桁の「N.N tok/s」にする", "引数": {"speed": "生成の速さ（float、トークン毎秒、0 以上の有限値）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "speed が int/float でない、または bool", "ValueError": "speed が NaN、無限大、または負"}}
def neo_chat_tokens_per_sec_text(speed: float) -> str:
    # bool は int のサブクラスなので、数値判定より前に明示的に弾く
    if isinstance(speed, bool) or not isinstance(speed, (int, float)):
        raise TypeError("生成の速さは数値で指定してください")
    value = float(speed)
    # NaN と無限大は表示できる数字ではないので弾く
    if math.isnan(value) or math.isinf(value):
        raise ValueError("生成の速さは有限の数で指定してください")
    # 速さは毎秒の量なので負にはならない
    if value < 0.0:
        raise ValueError("生成の速さは 0 以上である必要があります")
    return f"{value:.1f} tok/s"
