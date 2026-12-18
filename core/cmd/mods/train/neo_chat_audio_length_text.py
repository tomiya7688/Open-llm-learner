# 判断: 純粋関数。副作用なし。
import math


# {"責務": "音声の長さを m:ss の文字列にする", "処理": "秒を小数点以下切り捨てで整数にし、分と 2 桁の秒に分けて「m:ss」にする", "引数": {"seconds": "音声の長さ（秒、float または int の 0 以上）"}, "戻り値": "m:ss 形式の文字列（str）", "エラー": {"TypeError": "float・int 以外（bool を含む）", "ValueError": "負の値、NaN、無限大"}}
def neo_chat_audio_length_text(seconds: float) -> str:
    # bool は int の一種だが、長さとして扱わず拒否する
    if isinstance(seconds, bool) or not isinstance(seconds, (float, int)):
        raise TypeError("seconds は float または int で指定してください")
    # NaN と無限大は長さとして表せないので値エラーにする
    if math.isnan(seconds) or math.isinf(seconds):
        raise ValueError("seconds は有限の数で指定してください")
    # 負の長さは表せないので値エラーにする
    if seconds < 0:
        raise ValueError("seconds は 0 以上で指定してください")
    total = int(seconds)
    minutes, rest = divmod(total, 60)
    return f"{minutes}:{rest:02d}"
