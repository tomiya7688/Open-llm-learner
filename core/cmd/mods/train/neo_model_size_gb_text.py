# 判断: 約のバイト数は params * bits / 8 で求め、1024 進で GB にする。小数第1位は .5 を切り上げる（組み込みの round は偶数丸めのため使わない）。bool は整数として扱わず TypeError とする。
import math

# 受け付ける精度のビット数
_ALLOWED_BITS = (4, 8, 16, 32)


# {"責務": {"model_size_gb_text": "パラメータ数と精度のビット数から、約のバイト数を「約 1.5 GB」の文字列にする"}, "処理": ["params と bits の型を確かめる（bool を含む）", "params が 1 以上か、bits が 4, 8, 16, 32 のいずれかか確かめる", "params * bits / 8 のバイト数を 1024 の 3 乗で割って GB にする", "小数第1位を .5 切り上げで丸め「約 X.X GB」の文字列にする"], "引数": {"params": "パラメータ数。1 以上の int（bool 不可）", "bits": "精度のビット数。4, 8, 16, 32 のいずれかの int（bool 不可）"}, "戻り値": {"文字列": "「約 1.5 GB」の形の表示文字列"}, "エラー": {"TypeError": "params または bits が int でない（bool を含む）", "ValueError": "params が 1 未満、または bits が 4, 8, 16, 32 以外"}}
def model_size_gb_text(params: int, bits: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(params, bool) or not isinstance(params, int):
        raise TypeError("params は int で指定してください")
    if isinstance(bits, bool) or not isinstance(bits, int):
        raise TypeError("bits は int で指定してください")
    # 値の範囲を確認する
    if params < 1:
        raise ValueError("params は 1 以上である必要があります")
    if bits not in _ALLOWED_BITS:
        raise ValueError("bits は 4, 8, 16, 32 のいずれかである必要があります")
    # バイト数を 1024 進の GB にする
    size_gb = params * bits / 8 / (1024 ** 3)
    # 小数第1位を .5 切り上げで丸める
    tenths = math.floor(size_gb * 10 + 0.5)
    return f"約 {tenths / 10:.1f} GB"
