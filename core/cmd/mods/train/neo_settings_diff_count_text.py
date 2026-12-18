# 判断: 純粋関数。副作用なし。
# {"責務":"設定の変更数を、画面に出す短い文にする","処理":"型と範囲を確かめ、0 件なら「変更なし」、1 件以上なら「N 件変更」にする","引数":"count: 設定の変更数（int、0 以上）","戻り値":"「変更なし」または「N 件変更」の str","エラー":"count が int でない、または bool の時は TypeError、負の数の時は ValueError"}
def neo_settings_diff_count_text(count):
    # bool は int の一種だが、件数としては扱わずに拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 件数は 0 以上なので、負の数は拒否する
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    # 変更が無い時は件数を出さず、無いことを伝える
    if count == 0:
        return "変更なし"
    return f"{count} 件変更"
