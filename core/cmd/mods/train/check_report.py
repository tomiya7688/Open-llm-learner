"""学習結果の点検レポート（文字化けと長さの分布）を日本語の一覧にまとめるモジュール。

find_bad_text（文字化けの検査）と length_histogram（長さの分布）の戻り値を受け取り、
見出し付きのテキストにする。画面・学習本体からは呼び出さず、単体で検査できる集計だけを持つ。
標準ライブラリのみに依存する。
"""


# {
#   "責務": { "_check_bad_text_items": "文字化けの検査結果の型を確かめる" },
#   "処理": [
#     "引数が list か検査し、違えば TypeError を出す",
#     "各要素が dict で line（int）と reason（str）を持つか検査し、違えば TypeError を出す"
#   ],
#   "引数": { "bad_text": "find_bad_text の戻り値（各要素は {\"line\": 行番号, \"reason\": 理由}）" },
#   "戻り値": { "items": "検査を通った bad_text と同じ list" },
#   "フィールド": {},
#   "副作用": "なし（引数は書き換えない）",
#   "エラー": {
#     "TypeError": "bad_text が list でない、要素が dict でない、または line・reason の型が違う"
#   },
#   "補足": ["bool は int の部分型だが、行番号としては不正として扱う"]
# }
def _check_bad_text_items(bad_text):
    # 全体が list であることを先に確かめる
    if not isinstance(bad_text, list):
        raise TypeError("bad_text は list で指定してください")
    # 各要素の形を確かめる
    for item in bad_text:
        if not isinstance(item, dict):
            raise TypeError("bad_text の要素は dict で指定してください")
        line = item.get("line")
        reason = item.get("reason")
        if isinstance(line, bool) or not isinstance(line, int):
            raise TypeError("bad_text の line は int で指定してください")
        if not isinstance(reason, str):
            raise TypeError("bad_text の reason は str で指定してください")
    return bad_text


# {
#   "責務": { "_check_length_hist_items": "長さの分布（区間の下限 -> 件数）の型を確かめる" },
#   "処理": [
#     "引数が dict か検査し、違えば TypeError を出す",
#     "各キーが int（bool を除く）、各値が件数の int（bool を除く）か検査し、違えば TypeError を出す"
#   ],
#   "引数": { "length_hist": "length_histogram の戻り値（キーは区間の下限 int、値は件数 int）" },
#   "戻り値": { "items": "検査を通った length_hist と同じ dict" },
#   "フィールド": {},
#   "副作用": "なし（引数は書き換えない）",
#   "エラー": {
#     "TypeError": "length_hist が dict でない、またはキーや値の型が int でない"
#   },
#   "補足": ["件数は負の値も型としては受け付ける。意味の検査は行わない"]
# }
def _check_length_hist_items(length_hist):
    # 全体が dict であることを先に確かめる
    if not isinstance(length_hist, dict):
        raise TypeError("length_hist は dict で指定してください")
    # キーと値がともに int であることを確かめる
    for lower, count in length_hist.items():
        if isinstance(lower, bool) or not isinstance(lower, int):
            raise TypeError("length_hist のキーは int で指定してください")
        if isinstance(count, bool) or not isinstance(count, int):
            raise TypeError("length_hist の値（件数）は int で指定してください")
    return length_hist


# {
#   "責務": { "_format_bad_text_section": "文字化けの検査結果を見出し付きの節の行の一覧にする" },
#   "処理": [
#     "検査結果が空なら「問題は見つかりませんでした。」の1行を返す",
#     "検査結果があれば、行番号と理由を「- 行 N: 理由」の箇条書きにする"
#   ],
#   "引数": { "items": "_check_bad_text_items を通った文字化けの検査結果の list" },
#   "戻り値": { "lines": "節の本文の行の list（見出しは含まない）" },
#   "フィールド": {},
#   "副作用": "なし",
#   "エラー": {},
#   "補足": ["行の順は入力の順を保つ"]
# }
def _format_bad_text_section(items):
    # 問題がなければ、その旨の1行だけを返す
    if not items:
        return ["問題は見つかりませんでした。"]
    # 行番号と理由を箇条書きにする
    return ["- 行 %d: %s" % (item["line"], item["reason"]) for item in items]


# {
#   "責務": { "_format_length_section": "長さの分布を見出し付きの節の行の一覧にする" },
#   "処理": [
#     "分布が空なら「データがありません。」の1行を返す",
#     "分布があれば、区間の下限（昇順）ごとに「- 下限 N 文字以上: M 件」の箇条書きにする"
#   ],
#   "引数": { "items": "_check_length_hist_items を通った長さの分布の dict" },
#   "戻り値": { "lines": "節の本文の行の list（見出しは含まない）" },
#   "フィールド": {},
#   "副作用": "なし",
#   "エラー": {},
#   "補足": ["区間の幅は dict に含まれないため、上限は表示せず下限だけを示す"]
# }
def _format_length_section(items):
    # 分布が空なら、その旨の1行だけを返す
    if not items:
        return ["データがありません。"]
    # 区間の下限を昇順に並べ、件数を添える
    return [
        "- 下限 %d 文字以上: %d 件" % (lower, items[lower])
        for lower in sorted(items)
    ]


# {
#   "責務": { "build_check_report": "文字化けの検査結果と長さの分布を、見出し付きの日本語の一覧にまとめる" },
#   "処理": [
#     "bad_text と length_hist の型を確かめ、違えば TypeError を出す",
#     "「## 文字化け」の見出しの下に、文字化けの一覧か「問題は見つかりませんでした。」を置く",
#     "「## 長さの分布」の見出しの下に、区間ごとの件数か「データがありません。」を置く",
#     "二つの節を空行で区切り、改行で連結した文字列を返す"
#   ],
#   "引数": {
#     "bad_text": "find_bad_text の戻り値（各要素は {\"line\": 行番号, \"reason\": 理由}）",
#     "length_hist": "length_histogram の戻り値（キーは区間の下限、値は件数）"
#   },
#   "戻り値": { "report": "見出し付きの日本語の点検レポート（str）" },
#   "フィールド": {},
#   "副作用": "なし（引数は書き換えない）",
#   "エラー": {
#     "TypeError": "bad_text が list でない、要素の形が違う、または length_hist が dict でない、キーや値が int でない"
#   },
#   "補足": [
#     "文字化けが無いときは「問題は見つかりませんでした。」を返す",
#     "出力は文字列のみで、ファイルへの書き出しは行わない"
#   ]
# }
def build_check_report(bad_text: list[dict], length_hist: dict) -> str:
    # 引数の型は計算の前にすべて確かめる
    items_bad = _check_bad_text_items(bad_text)
    items_hist = _check_length_hist_items(length_hist)

    # 文字化けの節と長さの分布の節を順に組み立てる
    lines = ["## 文字化け"]
    lines.extend(_format_bad_text_section(items_bad))
    lines.append("")
    lines.append("## 長さの分布")
    lines.extend(_format_length_section(items_hist))

    # 改行で連結して1つの文字列にする
    return "\n".join(lines)
