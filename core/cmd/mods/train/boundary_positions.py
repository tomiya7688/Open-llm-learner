"""空白と句読点による区切り位置を求める純粋な関数を提供する。

画面や学習本体からは呼ばず、標準ライブラリだけで動く。
"""

import unicodedata

# ASCII の空白（Zs 以外に分類されるもの）。
# 理由: unicodedata の Zs にはタブや改行が入らないため、個別に加える。
_ASCII_WHITESPACE = frozenset(" \t\n\r\f\v")

# 区切りとする句読点。ASCII の .,;:!? と、日本語の 、。！？ を含む。
_PUNCTUATION = frozenset(".,;:!?、。！？")


# 責務・処理・引数・戻り値・副作用・エラー・補足を JSON 風に記した宣言コメント。
# {
#   "責務": { "boundary_positions": "文字列を空白と句読点で区切った後ろの位置を昇順で返す" },
#   "処理": [
#     "入力が str でなければ ValueError を送出する",
#     "各文字が区切り文字（空白または句読点）かを判定する",
#     "連続する区切り文字の並びを1つにまとめ、並びの直後の位置を記録する",
#     "末尾（len(text)）の位置は含めず、昇順で返す"
#   ],
#   "引数": { "text": "区切り位置を求める対象の文字列" },
#   "戻り値": { "positions": "区切りの後ろの位置（0 から len(text) 未満）の昇順リスト" },
#   "副作用": {},
#   "エラー": { "ValueError": "text が str でない場合" },
#   "補足": [
#     "空文字列は空リストを返す",
#     "空白は unicodedata の Zs と ASCII の空白を対象とする",
#     "先頭の位置 0 は含めない"
#   ]
# }
def boundary_positions(text: str) -> list[int]:
    # 型が str でなければ処理を始めない。
    if not isinstance(text, str):
        raise ValueError("text は str である必要があります")

    positions: list[int] = []
    n = len(text)
    i = 0
    while i < n:
        # 区切り文字でない文字は読み飛ばす。
        if not _is_separator(text[i]):
            i += 1
            continue
        # 連続する区切り文字の終わりまで進め、並び全体で1つの区切りにする。
        j = i
        while j < n and _is_separator(text[j]):
            j += 1
        # 並びの直後の位置を記録する。末尾（n）は区切りとして含めない。
        if j < n:
            positions.append(j)
        i = j
    return positions


# 1文字が区切り文字（空白または句読点）かを判定する内部関数。
# {
#   "責務": { "_is_separator": "1文字が空白または区切り句読点かを判定する" },
#   "処理": [
#     "ASCII の空白集合に含まれるかを確認する",
#     "unicodedata の Zs 分類かを確認する",
#     "区切り句読点の集合に含まれるかを確認する"
#   ],
#   "引数": { "ch": "判定する1文字" },
#   "戻り値": { "result": "区切り文字なら True、それ以外は False" },
#   "副作用": {},
#   "エラー": {},
#   "補足": []
# }
def _is_separator(ch: str) -> bool:
    if ch in _ASCII_WHITESPACE:
        return True
    if unicodedata.category(ch) == "Zs":
        return True
    return ch in _PUNCTUATION
