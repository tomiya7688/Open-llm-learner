# 判断: 純粋関数。副作用なし。
# ダウンロードの速さ（バイト毎秒）を「N.N MB/s」の文字にする（U9124）。
# 1024 倍基準で、小数は 1 桁に丸める。

import math

_MB = 1024 * 1024


# {"責務":"速さ（バイト毎秒）を MB/s の文字にする","処理":["型を確かめる（bool は拒否）","有限で 0 以上かを確かめる","1024 倍で割り、小数 1 桁にする"],"引数":"bytes_per_sec: 速さ（float、0 以上、バイト毎秒。int も数として受ける）","戻り値":"例 1.5 MB/s の文字列（str）","エラー":"数でない時は TypeError。負・無限大・NaN は ValueError"}
def neo_download_speed_text(bytes_per_sec):
    # bool は数として扱わず、数値以外は型違いとして拒否する
    if isinstance(bytes_per_sec, bool) or not isinstance(bytes_per_sec, (int, float)):
        raise TypeError("速さは float（バイト毎秒）で指定してください")
    # NaN や無限大、負の速さは表示の意味が無いので拒否する
    if not math.isfinite(bytes_per_sec) or bytes_per_sec < 0:
        raise ValueError("速さは有限で 0 以上にしてください")
    return f"{bytes_per_sec / _MB:.1f} MB/s"
