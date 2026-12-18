# 判断: 残り時間は切り上げで整数の秒にする（小数の残りでも切り捨てると早すぎる表示になるため）。速度 0 以下は割り算ができないので ValueError とする。
import math


# {"責務": "ダウンロードの残り時間を「あと約 N 秒」の表示にする", "処理": "remaining_bytes を bytes_per_sec で割った秒数を切り上げ、「あと約 N 秒」を返す", "引数": {"remaining_bytes": "残りのバイト数。0 以上の int", "bytes_per_sec": "速度（バイト/秒）。0 より大きい有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "remaining_bytes が int でない、または bytes_per_sec が数値でない（bool を含む）", "ValueError": "remaining_bytes が負、または bytes_per_sec が 0 以下または有限でない"}}
def neo_download_eta_text(remaining_bytes: int, bytes_per_sec: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(remaining_bytes, bool) or not isinstance(remaining_bytes, int):
        raise TypeError("remaining_bytes は int で指定してください")
    if isinstance(bytes_per_sec, bool) or not isinstance(bytes_per_sec, (int, float)):
        raise TypeError("bytes_per_sec は数値で指定してください")
    # 値の範囲を確認する
    if remaining_bytes < 0:
        raise ValueError("remaining_bytes は 0 以上である必要があります")
    if not math.isfinite(bytes_per_sec) or bytes_per_sec <= 0:
        raise ValueError("bytes_per_sec は 0 より大きい有限な値である必要があります")
    # 残り秒数を切り上げて整数にする
    seconds = math.ceil(remaining_bytes / bytes_per_sec)
    return f"あと約 {seconds} 秒"
