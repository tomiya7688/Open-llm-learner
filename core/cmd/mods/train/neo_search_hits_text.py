# 判断: 純粋関数。副作用なし。
# {"責務":"検索の件数を表示文にする","処理":"bool と非 int を TypeError、負数を ValueError で弾き、0 件は「見つからなかった」、1 件以上は「N 件見つかった」を作る","引数":{"count":"検索件数（int 0 以上。bool は不可）"},"戻り値":"表示用の文字列","エラー":{"TypeError":"count が int 以外、または bool","ValueError":"count が 0 未満"}}
def neo_search_hits_text(count: int) -> str:
    # bool は int のサブクラスなので、整数判定より前に明示的に弾く
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("件数は整数で指定してください")
    # 件数は 0 以上。負の件数は検索結果として成り立たない
    if count < 0:
        raise ValueError("件数は 0 以上である必要があります")
    # 0 件のときだけ別の言い回しにする
    if count == 0:
        return "見つからなかった"
    return f"{count} 件見つかった"
