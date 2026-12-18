# 判断: 純粋関数。副作用なし。
# 生成した画像の件数を表示文字列にする。


# {"責務":"生成画像の件数を「画像 N 枚」または「画像なし」の表示文字列にする","処理":"count が int（bool を除く）で 0 以上なら、0 のとき「画像なし」、それ以外は「画像 N 枚」にする","引数":{"count":"生成した画像の件数（int、0 以上）"},"戻り値":"表示用の str","エラー":{"TypeError":"count が int でない（bool を含む）","ValueError":"count が 0 未満"}}
def neo_chat_image_count_text(count: int) -> str:
    # 型を先に確認する（bool は int として扱わず拒否する）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の件数は仕様外なので例外にする
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    # 0 件は専用の文言にする
    if count == 0:
        return "画像なし"
    return f"画像 {count} 枚"
