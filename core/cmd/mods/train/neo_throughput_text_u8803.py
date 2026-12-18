# 判断: 毎分の件数は整数に切り捨てる（仕様どおり）。経過秒は 0 より大きい必要があるため、0 以下や有限でない値は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "処理件数と経過秒から毎分の処理件数を日本語の一行にする", "処理": "件数を 60 秒あたりに換算し、整数に切り捨てて「毎分 N 件」の形で返す", "引数": {"count": "処理した件数。0 以上の int", "elapsed_sec": "経過秒。0 より大きい有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "count が int でない、または elapsed_sec が数値でない（bool を含む）", "ValueError": "count が負、または elapsed_sec が 0 以下または有限でない"}}
def neo_throughput_text_u8803(count: int, elapsed_sec: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(elapsed_sec, bool) or not isinstance(elapsed_sec, (int, float)):
        raise TypeError("elapsed_sec は数値で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if isinstance(elapsed_sec, float) and not math.isfinite(elapsed_sec):
        raise ValueError("elapsed_sec は有限な値である必要があります")
    if elapsed_sec <= 0:
        raise ValueError("elapsed_sec は 0 より大きい必要があります")
    # 60 秒あたりに換算し、整数に切り捨てる
    per_minute = math.floor(count * 60 / elapsed_sec)
    return f"毎分 {per_minute} 件"
