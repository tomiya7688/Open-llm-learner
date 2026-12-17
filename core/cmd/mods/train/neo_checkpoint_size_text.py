# 判断: 四捨五入は .5 を切り上げる。負または有限でない size_mb と負の count は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "チェックポイントの合計サイズと件数を日本語の一行にする", "処理": "size_mb を四捨五入して整数の MB にし、件数と合わせて「合計 530MB（5 件）」の形で返す", "引数": {"size_mb": "合計サイズ（MB）。0 以上の有限な数", "count": "件数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "size_mb が数値でない、または count が int でない（bool を含む）", "ValueError": "size_mb が負または有限でない、または count が負"}}
def checkpoint_size_line(size_mb: float, count: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(size_mb, bool) or not isinstance(size_mb, (int, float)):
        raise TypeError("size_mb は数値で指定してください")
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 値の範囲を確認する
    if isinstance(size_mb, float) and not math.isfinite(size_mb):
        raise ValueError("size_mb は有限な値である必要があります")
    if size_mb < 0:
        raise ValueError("size_mb は 0 以上である必要があります")
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # .5 は切り上げる四捨五入にする（組み込みの round は偶数丸めのため使わない）
    total = math.floor(size_mb + 0.5)
    return f"合計 {total}MB（{count} 件）"
