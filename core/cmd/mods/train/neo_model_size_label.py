# 判断: 純粋関数。副作用なし。
import math

# 1 MB と 1 GB のバイト数（1024 進）
_MB = 1024 ** 2
_GB = 1024 ** 3


# {"責務":"モデルの大きさ（バイト）を「N.N MB」または「N.N GB」（1 GB 以上）の表示文字列にする","処理":"size_bytes が int（bool 不可）か、0 以上かを確かめる。1 GB 以上なら GB、未満なら MB にし、小数第1位を .5 切り上げで丸めて文字列にする","引数":"size_bytes: モデルの大きさ（バイト、0 以上の int）","戻り値":"「1.5 GB」または「512.0 MB」の形の str","エラー":"size_bytes が int でない（bool を含む）時 TypeError、0 未満の時 ValueError"}
def neo_model_size_label(size_bytes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise TypeError("size_bytes は int で指定してください")
    # 負の大きさは表示できないので ValueError にする
    if size_bytes < 0:
        raise ValueError("size_bytes は 0 以上である必要があります")
    # 1 GB 以上は GB、それ未満は MB の単位で小数第1位まで求める
    if size_bytes >= _GB:
        value, unit = size_bytes / _GB, "GB"
    else:
        value, unit = size_bytes / _MB, "MB"
    # 小数第1位を .5 切り上げで丸める（組み込みの round は偶数丸めのため使わない）
    tenths = math.floor(value * 10 + 0.5)
    return f"{tenths / 10:.1f} {unit}"
