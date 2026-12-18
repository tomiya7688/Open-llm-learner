# 判断: 境界値は仕様どおり 80 と 50 を含む側（以上）に入れる。0〜100 の範囲外は ValueError、型違い（bool を含む）は TypeError とする。
# 判断の補足: 点は int のみを受け付ける。小数の点は仕様外のため TypeError にする。


# {"責務": "品質の点を日本語の評価ラベルにする", "処理": "score が 80 以上なら「良い」、50 以上なら「普通」、それ未満なら「要確認」を返す", "引数": {"score": "品質の点。0 以上 100 以下の int"}, "戻り値": "評価ラベルの文字列", "エラー": {"TypeError": "score が int でない、または bool である", "ValueError": "score が 0 未満または 100 を超える"}}
def neo_quality_score_label(score: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(score, bool) or not isinstance(score, int):
        raise TypeError("score は int で指定してください")
    # 値の範囲を確認する
    if score < 0 or score > 100:
        raise ValueError("score は 0 以上 100 以下である必要があります")
    # 境界値は以上の側に含める
    if score >= 80:
        return "良い"
    if score >= 50:
        return "普通"
    return "要確認"
