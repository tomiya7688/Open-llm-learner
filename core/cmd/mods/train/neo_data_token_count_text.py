# 判断: 純粋関数。副作用なし。
# 補足: 千未満は「N トークン」、千以上は小数第1位（切り捨て）の「N.N 千トークン」にする。

# {"責務":"トークンの数を表示用の文字列にする","処理":"型と 0 以上を確かめ、千未満は整数のまま、千以上は千の位と百の位（切り捨て）から「N.N 千トークン」を作る","引数":{"count":"トークンの数。int（bool 不可）、0 以上"},"戻り値":"表示用の文字列（str）","エラー":{"TypeError":"count が int でない（bool を含む）","ValueError":"count が 0 未満"}}
def neo_data_token_count_text(count: int) -> str:
    # 型を先に確認する（bool は int 扱いのため除外する）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の数は表示の対象外
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    # 千未満はそのまま表示する
    if count < 1000:
        return f"{count} トークン"
    # 千以上は整数の計算で千の位と百の位を取り、浮動小数点の誤差を避ける
    whole = count // 1000
    tenth = (count % 1000) // 100
    return f"{whole}.{tenth} 千トークン"
