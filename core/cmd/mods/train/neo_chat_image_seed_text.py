# 判断: 純粋関数。副作用なし。
# 画像の種を表示文字列にする。


# {"責務":"画像の種を「種 N」の表示文字列にする","処理":"seed が int（bool を除く）で 0 以上なら「種 N」の形にする","引数":{"seed":"画像の種（int、0 以上）"},"戻り値":"「種 N」の形の str","エラー":{"TypeError":"seed が int でない（bool を含む）","ValueError":"seed が 0 未満"}}
def neo_chat_image_seed_text(seed: int) -> str:
    # 型を先に確認する（bool は int として扱わず拒否する）
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int で指定してください")
    # 負の種は仕様外なので例外にする
    if seed < 0:
        raise ValueError("seed は 0 以上で指定してください")
    return f"種 {seed}"
