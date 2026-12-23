# {
#   "責務": "保存件数と合計バイト数から、利用量の表示文字列を組み立てる",
#   "処理": "件数と合計バイトを検証し、合計バイトを B / KB / MB / GB のいずれかに換算して整形する。換算は1024進法、小数は1桁",
#   "引数": {
#     "count": "保存件数（0以上の int）",
#     "total_bytes": "合計バイト数（0以上の int）"
#   },
#   "戻り値": "『保存 N 件・合計 X』形式の str",
#   "副作用": "なし（入出力を行わない純粋関数）",
#   "エラー": {
#     "TypeError": "bool、または int 以外の型が渡された時",
#     "ValueError": "count または total_bytes が負数の時"
#   },
#   "補足": "1024 B 未満は整数のまま B、1024 KiB 未満は KB、1024 MiB 未満は MB、それ以上は GB。小数部は format の丸め（偶数丸め）に従う"
# }
def usage_text(count: int, total_bytes: int) -> str:
    # 引数の型と値を検証する（bool は int の部分型なので先に除外する）
    _check_int(count, "count")
    _check_int(total_bytes, "total_bytes")
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if total_bytes < 0:
        raise ValueError("total_bytes は 0 以上である必要があります")
    return f"保存 {count} 件・合計 {_human_size(total_bytes)}"


# {
#   "責務": "引数が bool を除く int であることを確認する",
#   "処理": "bool を先に除外し、int 以外なら TypeError を送出する",
#   "引数": {
#     "value": "検査対象の値",
#     "name": "エラーメッセージに出す引数名"
#   },
#   "戻り値": "なし（不正時は例外を送出）",
#   "副作用": "なし",
#   "エラー": {"TypeError": "bool または int 以外の型の時"},
#   "補足": "内部用の関数"
# }
def _check_int(value: object, name: str) -> None:
    # bool は int のサブクラスなので、int 判定より前に拒否する
    if isinstance(value, bool):
        raise TypeError(f"{name} は bool ではなく int で指定してください")
    if not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")


# {
#   "責務": "バイト数を人が読みやすい単位の文字列に換算する",
#   "処理": "1024 未満は B、1024 KiB 未満は KB、1024 MiB 未満は MB、それ以上は GB として整形する",
#   "引数": {"num_bytes": "0以上に検証済みの int のバイト数"},
#   "戻り値": "『N B』『N.N KB』『N.N MB』『N.N GB』のいずれかの str",
#   "副作用": "なし",
#   "エラー": {"なし": "引数は呼び出し元で検証済みを前提とする"},
#   "補足": "小数1桁の format は偶数丸めで行われる"
# }
def _human_size(num_bytes: int) -> str:
    # 単位境界ごとに換算して表示する
    kib = 1024
    mib = kib * 1024
    gib = mib * 1024
    if num_bytes < kib:
        return f"{num_bytes} B"
    # 小数第 1 位に丸めた後に 1024 になる時は、上の単位で表示する（1024.0 KB を出さない）
    if num_bytes < mib and round(num_bytes / kib, 1) < 1024:
        return f"{num_bytes / kib:.1f} KB"
    if num_bytes < gib and round(num_bytes / mib, 1) < 1024:
        return f"{num_bytes / mib:.1f} MB"
    if num_bytes < gib:
        return f"{num_bytes / mib:.1f} MB" if round(num_bytes / mib, 1) < 1024 else f"{num_bytes / gib:.1f} GB"
    return f"{num_bytes / gib:.1f} GB"
