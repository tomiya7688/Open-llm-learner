# バイト数を 1000 進の単位（B・KB・MB・GB）の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 負の値と bool・int 以外は拒否し、GB を超える値も GB で表す（例: 5000GB）。小数は 1 桁で四捨五入し、0 の小数は省く

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP


# 1000 進の単位の並び（小さい順）
UNITS = ("B", "KB", "MB", "GB")


# {"責務":{"format_bytes":"バイト数を 1000 進の単位の文字列にする"},
#  "処理":["n が int（bool を除く）か確かめ、違えば TypeError にする","負の値なら ValueError にする","単位を小さい順に試し、小数 1 桁に四捨五入した値が 1000 未満になる単位を選ぶ","B 以外は小数 1 桁を付け、末尾の .0 を省いて単位を付ける"],
#  "引数":{"n":"バイト数（0 以上の整数）"},
#  "戻り値":{"text":"単位付きの文字列（例: 1500 なら 1.5KB、999 なら 999B）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"n が int でない時（bool を含む）","ValueError":"n が負の時"},
#  "補足":["四捨五入で 1000 になる場合は次の単位へ繰り上げる（例: 999950 は 1MB）"]}
def format_bytes(n: int) -> str:
    # 型を確かめる（bool は int の一種だが、量としては不正なので除く）
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n は整数で指定してください")

    # 負の量は表せないので拒否する
    if n < 0:
        raise ValueError("n は 0 以上で指定してください")

    # 単位を小さい順に試し、四捨五入後に 1000 未満になる単位を選ぶ
    last = len(UNITS) - 1
    for i, unit in enumerate(UNITS):
        # この単位での値（小数のずれを避けるため Decimal で計算する）
        value = Decimal(n) / Decimal(1000 ** i)
        # 小数 1 桁に四捨五入する
        rounded = value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

        # 最大単位か、四捨五入後に 1000 未満なら、この単位で表す
        if i == last or rounded < 1000:
            # B は整数のまま表す
            if i == 0:
                return str(n) + unit
            # 末尾の .0 を省いて単位を付ける
            text = format(rounded.normalize(), "f")
            return text + unit

    # 反復で必ず return するため、ここには届かない
    raise AssertionError("単位の選択に失敗しました")
