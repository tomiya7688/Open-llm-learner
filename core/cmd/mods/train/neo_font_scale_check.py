# 判断: 純粋関数。副作用なし。
# 文字の大きさの下限と上限（両端を含む）
_MIN_SCALE = 0.8
_MAX_SCALE = 2.0


# {"責務":"文字の大きさが許される範囲にあるかを確かめる","処理":"型を確かめ、0.8 以上 2.0 以下なら ok、外れたら problems に「文字の大きさが範囲外」を入れる","引数":"scale: 文字の大きさ（float、int も数として受け付ける）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書。範囲内なら problems は空","エラー":"scale が数でない時、または bool の時は TypeError"}
def neo_font_scale_check(scale):
    # bool は数として扱わず拒否する
    if isinstance(scale, bool) or not isinstance(scale, (int, float)):
        raise TypeError("scale は float で指定してください")
    # 両端を含むので、下限と上限のどちらも範囲内とする
    if _MIN_SCALE <= scale <= _MAX_SCALE:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["文字の大きさが範囲外"]}
