# 判断: 終了コードは int だけを受け付け、bool は整数として扱わず TypeError にする。0 と 2 は固定の語、それ以外は番号付きの語にする。
# {"責務": "終了コードを日本語の短い案内にする", "処理": "0 は「正常終了」、2 は「使い方の誤り」、他は「異常終了 N」の文字列を返す", "引数": {"code": "終了コード（int）"}, "戻り値": "日本語の案内（str）", "エラー": {"TypeError": "code が int でない場合、または bool の場合"}}
def neo_exit_hint_text(code: int) -> str:
    # 型を先に確認する（bool は int の一種だが拒否する）
    if isinstance(code, bool) or not isinstance(code, int):
        raise TypeError("code は int で指定してください")
    # 0 は正常、2 は使い方の誤りとして固定の語にする
    if code == 0:
        return "正常終了"
    if code == 2:
        return "使い方の誤り"
    # それ以外は番号を付けた異常終了にする
    return f"異常終了 {code}"
