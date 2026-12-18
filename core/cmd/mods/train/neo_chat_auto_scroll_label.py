# 判断: 純粋関数。副作用なし。
# 自動で下まで送る設定（bool）を表示名に変えるモジュール（U9223）。外部への通信・I/O は行わない。


# {"責務":"自動で下まで送る設定を「有効」または「無効」の表示名に変える","処理":"設定の型が bool かを確かめ、真なら有効、偽なら無効を返す","引数":"enabled: bool。自動で下まで送るかどうか","戻り値":"表示名（str）。「有効」または「無効」","エラー":"enabled が bool 以外なら TypeError。整数の 1 や 0 も bool とは扱わず拒否する"}
def auto_scroll_label(enabled):
    # bool でなければ拒否する。int を親クラスとして通すと 1 や 0 が通るので、型を厳密に見る。
    if not isinstance(enabled, bool):
        raise TypeError("enabled は bool にしてください")
    return "有効" if enabled else "無効"
