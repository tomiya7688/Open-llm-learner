"""チェックポイントの保持対象を決める純粋関数を提供するモジュール。

ファイルの削除や入出力は行わず、件数と容量の上限から「残す」「消す」の一覧だけを返す。
標準ライブラリのみに依存する。
"""

import re


# 連番のチェックポイント名（checkpoint-step<数字>.pt）に一致する正規表現。
# 数字は ASCII の 0〜9 だけを許可し、\d は使わない（全角数字などを含めないため）。
_STEP_NAME_PATTERN = re.compile(r"checkpoint-step([0-9]+)\.pt")


# _newness_key
# {
#   "責務": "チェックポイント名から、新しさの比較に使う並べ替えキーを作る。",
#   "処理": "連番名なら (1, 番号の整数, 名前) を返し、それ以外なら (0, 0, 名前) を返す。連番名同士は数値として比べ、連番名は非連番名より新しいとみなす。",
#   "引数": {
#     "name": "ファイル名（文字列）。"
#   },
#   "戻り値": {
#     "key": "降順に並べると新しいものが先頭になるタプル。"
#   },
#   "副作用": "なし。",
#   "エラー": "なし。",
#   "補足": "同じ番号の名前（例: checkpoint-step5.pt と checkpoint-step05.pt）は名前の辞書順で決める。"
# }
def _newness_key(name: str) -> tuple[int, int, str]:
    # 連番名は数字の大きさで比べるため、先に数値を取り出す。
    match = _STEP_NAME_PATTERN.fullmatch(name)
    if match is not None:
        return (1, int(match.group(1)), name)
    # 連番でない名前は辞書順で比べ、連番名より古い側に置く。
    return (0, 0, name)


# plan_checkpoint_keep
# {
#   "責務": "チェックポイントのうち、件数と合計容量の上限内で残すものと消すものを決める。",
#   "処理": "名前の新しい順（連番名は数値、それ以外は辞書順。降順）に並べ、先頭から件数と合計バイト数を数えて上限を超えない間だけ残す。上限に達した最初のファイル以降はすべて消す対象とする。",
#   "引数": {
#     "sizes": "ファイル名からバイト数への対応（値は 0 以上の int）。",
#     "max_count": "残す件数の上限（0 以上の int）。",
#     "max_bytes": "残す合計バイト数の上限（0 以上の int）。"
#   },
#   "戻り値": {
#     "keep": "残す名前の一覧（新しい順）。",
#     "delete": "消す名前の一覧（新しい順）。"
#   },
#   "副作用": "なし。sizes と引数を変更しない。",
#   "エラー": "max_count か max_bytes が 0 未満なら ValueError。sizes の値が 0 未満なら ValueError。整数でない値も ValueError とする。",
#   "補足": "残す対象は必ず先頭からの連続した範囲になる。後ろの小さいファイルが収まる場合でも、先頭より新しいものを飛ばして残すことはしない。"
# }
def plan_checkpoint_keep(sizes: dict[str, int], max_count: int, max_bytes: int) -> dict:
    # 上限の検証を先に行い、不正な値では計算に入らないようにする。
    if isinstance(max_count, bool) or not isinstance(max_count, int) or max_count < 0:
        raise ValueError("max_count は 0 以上の int で指定してください")
    if isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or max_bytes < 0:
        raise ValueError("max_bytes は 0 以上の int で指定してください")

    # 各ファイルのサイズも検証し、負数や非整数が混ざっていれば拒否する。
    for name, size in sizes.items():
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise ValueError(f"sizes[{name!r}] は 0 以上の int で指定してください")

    # 新しいものから順に並べる。
    ordered = sorted(sizes, key=_newness_key, reverse=True)

    # 先頭から件数と合計容量を積み上げ、上限を超えた地点で残すのを止める。
    keep: list[str] = []
    total_bytes = 0
    cut_index = len(ordered)
    for index, name in enumerate(ordered):
        size = sizes[name]
        if len(keep) + 1 > max_count or total_bytes + size > max_bytes:
            cut_index = index
            break
        keep.append(name)
        total_bytes += size

    # 上限で止めた位置より後ろをすべて消す対象とする。
    delete = ordered[cut_index:]
    return {"keep": keep, "delete": delete}
