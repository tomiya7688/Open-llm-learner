# 判断: 純粋関数。副作用なし。平均トークン数を小数第1位までの表示文字列にする。


# {"責務":"平均トークン数を表示用の文字列にする","処理":"数値型（bool 以外）と 0 以上を確認し、小数第1位の「平均 N.N トークン」にする","引数":{"mean":"平均トークン数（float、0 以上）"},"戻り値":"表示用の文字列（str）","エラー":{"TypeError":"mean が数値でない（bool を含む）","ValueError":"mean が 0 未満、または NaN"}}
def neo_data_tokens_mean_text(mean: float) -> str:
    # 型を先に確認する（bool は int 扱いのため除外する）
    if isinstance(mean, bool) or not isinstance(mean, (int, float)):
        raise TypeError("mean は float で指定してください")
    # 0 以上であることを確かめる（NaN は比較が偽になるため、この書き方で弾ける）
    if not mean >= 0:
        raise ValueError("mean は 0 以上で指定してください")
    return f"平均 {mean:.1f} トークン"
