# neo_call（Z141）の結果の辞書の列を、学習画面に出す一覧の行の列に整形する。標準ライブラリのみ。
# 判断: 値が無い項目（value が無い・None）は「なし」と出し、例外にしない。
# 判断: 結果が辞書でない項目は失敗として扱い、内容の欄を「なし」にする。

# 表示用の固定の文言
_LABEL_OK = "成功"
_LABEL_NG = "失敗"
_NONE_TEXT = "なし"


# {
#   "責務": { "neo_call_result_rows": "neo_call の結果の辞書の列を、一覧表示用の行の文字列の列にする" },
#   "処理": [
#     "入力が列でなければ空の列を返す",
#     "各項目を1から始まる番号つきで整形する",
#     "ok が真なら value を、偽なら error を表示対象にする",
#     "表示対象が無ければ「なし」と表示する"
#   ],
#   "引数": { "results": "neo_call の結果の辞書の列。各要素は ok・value・error を持つ辞書を想定する" },
#   "戻り値": { "rows": "表示用の行の文字列の列。例: 1: 成功 - 01:01:01" },
#   "補足": [
#     "純粋な関数。画面への描画や副作用は持たない",
#     "列でない入力は例外にせず空の列を返す"
#   ]
# }
def neo_call_result_rows(results):
    # 入力が列でない時は、表示する行がないので空の列を返す
    if not isinstance(results, (list, tuple)):
        return []

    rows = []
    # 番号は 1 から振る
    for index, item in enumerate(results, start=1):
        # 結果が辞書でない時は、失敗として扱う
        if not isinstance(item, dict):
            rows.append(_format_row(index, False, None, None))
            continue

        ok = bool(item.get("ok"))
        # 成功の時は value、失敗の時は error を表示対象にする
        if ok:
            detail = _display_or_none(item.get("value"))
            rows.append(_format_row(index, True, detail, None))
        else:
            detail = _display_or_none(item.get("error"))
            rows.append(_format_row(index, False, None, detail))
    return rows


# {
#   "責務": { "_format_row": "1件の結果を、番号・状態・内容をつないだ一行の文字列にする" },
#   "処理": [
#     "状態の文言を選ぶ",
#     "成功なら value、失敗なら error を内容にする",
#     "内容が None なら「なし」にする",
#     "番号と状態と内容を1行につなぐ"
#   ],
#   "引数": {
#     "index": "1 から始まる番号",
#     "ok": "成功なら真",
#     "value": "成功時の表示文字列。無ければ None",
#     "error": "失敗時の表示文字列。無ければ None"
#   },
#   "戻り値": { "line": "表示用の1行の文字列" }
# }
def _format_row(index, ok, value, error):
    # 状態の文言を選ぶ
    label = _LABEL_OK if ok else _LABEL_NG
    # 成功時は value、失敗時は error を内容にする。どちらも無ければ「なし」
    if ok:
        detail = value if value is not None else _NONE_TEXT
    else:
        detail = error if error is not None else _NONE_TEXT
    return f"{index}: {label} - {detail}"


# {
#   "責務": { "_display_or_none": "値を表示用の文字列にし、値が無い時は「なし」にする" },
#   "処理": [
#     "None なら「なし」を返す",
#     "空の文字列も値が無いものとして「なし」を返す",
#     "それ以外は文字列にして返す"
#   ],
#   "引数": { "value": "表示したい値" },
#   "戻り値": { "text": "表示用の文字列" }
# }
def _display_or_none(value):
    # 値が無い時は「なし」
    if value is None:
        return _NONE_TEXT
    # 空の文字列も値が無いものとして扱う
    text = str(value)
    if text == "":
        return _NONE_TEXT
    return text
