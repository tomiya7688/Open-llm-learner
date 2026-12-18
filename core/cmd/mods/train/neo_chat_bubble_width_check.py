# 判断: 純粋関数。副作用なし。
# 吹き出しの幅（int）が 40〜100 の範囲かを確かめ、外れていれば問題の文言を返す（U9218）。外部への通信・保存は行わない。
# {"責務":"吹き出しの幅が 40 から 100 の範囲かを確かめる","処理":"幅の型を検査し、範囲内なら ok、範囲外なら「吹き出しの幅が範囲外」を problems に入れる","引数":"value は吹き出しの幅（int、%）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"value が int でない（bool を含む）時は TypeError"}
def neo_chat_bubble_width_check(value: int) -> dict:
    # bool は int の部分類なので、先に除外して型違いとして拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("value は int で指定してください")
    # 両端 40 と 100 を含む範囲内なら ok
    if 40 <= value <= 100:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["吹き出しの幅が範囲外"]}
