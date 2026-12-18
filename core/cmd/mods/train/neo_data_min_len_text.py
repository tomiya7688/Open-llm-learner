# 判断: 純粋関数。副作用なし。
# 補足: 最小と最大の文字数（1 以上の int）を「N〜M 文字」の表示にする。最小が最大を超えたら ValueError。

# {"責務":"最小と最大の文字数を表示用の文字列にする","処理":"型を確かめ、それぞれが 1 以上か、最小が最大以下かを確かめてから「N〜M 文字」を作る","引数":{"min_len":"最小の文字数。int（bool 不可）、1 以上","max_len":"最大の文字数。int（bool 不可）、1 以上で min_len 以上"},"戻り値":"表示用の文字列（str）","エラー":{"TypeError":"int でない（bool を含む）時","ValueError":"1 未満の時、または最小が最大を超えている時"}}
def neo_data_min_len_text(min_len: int, max_len: int) -> str:
    # 型を先に確認する（bool は int 扱いのため除外する）
    for name, value in (("min_len", min_len), ("max_len", max_len)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 1 以上であることを確かめる
    if min_len < 1 or max_len < 1:
        raise ValueError("文字数は 1 以上で指定してください")
    # 最小が最大を超えていないことを確かめる
    if min_len > max_len:
        raise ValueError("最小の文字数が最大の文字数を超えています")
    return f"{min_len}〜{max_len} 文字"
