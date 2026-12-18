# 判断: 純粋関数。副作用なし。
# {"責務": "待ちの位置を日本語の一行にする", "処理": "位置の数をそのまま「順番待ち N 番目」の形に埋め込む", "引数": {"position": "待ちの位置（int 1 以上）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "position が int でない（bool を含む）", "ValueError": "position が 0 以下"}}
def queue_position_text(position: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(position, bool) or not isinstance(position, int):
        raise TypeError("position は int で指定してください")
    # 位置は 1 以上にする（0 以下は待ちの位置として成り立たない）
    if position < 1:
        raise ValueError("position は 1 以上である必要があります")
    return f"順番待ち {position} 番目"
