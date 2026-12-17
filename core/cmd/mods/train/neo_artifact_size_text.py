# 判断: 型違い（bool を含む）は TypeError、負の値は ValueError とする。1024 未満は B の整数表示、それ以上は 1024 進で小数 1 桁・四捨五入の表示にし、TB を超えても TB のまま表示する。
from decimal import Decimal, ROUND_HALF_UP


# {"責務": "バイト数を人が読みやすい「約 1.5 MB」の形の文字列にする", "処理": "1024 未満は B の整数表示にし、それ以上は 1024 進で単位を上げて小数 1 桁に四捨五入する。四捨五入後に 1024 以上になった時は次の単位へ繰り上げる", "引数": {"size_bytes": "バイト数。0 以上の int（bool 不可）"}, "戻り値": "「約 1.5 MB」の形の文字列", "エラー": {"TypeError": "size_bytes が int でない、または bool", "ValueError": "size_bytes が負"}}
def artifact_size_text(size_bytes: int) -> str:
    # 型を先に確認する。bool は int の一種だが、サイズとしては意味がないため拒否する
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise TypeError("size_bytes は int で指定してください")
    # 負のサイズは物理的にありえないため、範囲外として拒否する
    if size_bytes < 0:
        raise ValueError("size_bytes は 0 以上である必要があります")
    # 1024 未満はバイトのまま整数で表示する（小数にすると「512.0 B」と不自然になるため）
    if size_bytes < 1024:
        return f"約 {size_bytes} B"
    # float ではなく Decimal で割り、二進小数の誤差で丸めが揺れないようにする
    scaled = Decimal(size_bytes)
    for unit in ["KB", "MB", "GB", "TB"]:
        scaled = scaled / 1024
        # .5 は切り上げにする（組み込みの round は偶数丸めのため使わない）
        rounded = scaled.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        # 丸めた後に 1024 以上になった時は次の単位へ繰り上げる（例: 1023.96 KB は 1.0 MB と表示する）
        # TB は最大の単位なので、ここで必ず返す
        if rounded < 1024 or unit == "TB":
            return f"約 {rounded} {unit}"
    # 上のループは TB で必ず return するため、ここには到達しない
    raise AssertionError("到達しないはずの分岐です")
