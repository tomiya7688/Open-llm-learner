# 判断: 純粋関数。副作用なし。
# 一度に作る画像の件数を「N 枚同時」の表示にする。

# 一度に作れる画像の件数の下限と上限
BATCH_MIN = 1
BATCH_MAX = 4


# {"責務":"一度に作る画像の件数を「N 枚同時」の表示にする","処理":"bool と int 以外を TypeError にし、1 以上 4 以下なら「N 枚同時」を返す。範囲外は ValueError にする","引数":{"count":"一度に作る画像の件数（int）"},"戻り値":"表示文（str）","エラー":{"TypeError":"count が int 以外、または bool","ValueError":"件数が 1 未満、または 4 を超える"}}
def neo_chat_image_batch_text(count: int) -> str:
    # bool は int の部分類なので、int 判定の前に明示的に弾く
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 範囲外は仕様外の値として例外にする
    if not (BATCH_MIN <= count <= BATCH_MAX):
        raise ValueError("count は 1 以上 4 以下で指定してください")
    return f"{count} 枚同時"
