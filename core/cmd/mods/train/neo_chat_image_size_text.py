# 判断: 純粋関数。副作用なし。
# 画像の大きさ（バイト）を人が読む表示文字列にする。

# 1 KB と 1 MB のバイト数。2 進接頭語で換算する
_KB = 1024
_MB = 1024 * 1024


# {"責務":"整数の引数が bool でない int であり、下限以上かを確かめる","処理":"bool と int 以外を TypeError にし、下限未満を ValueError にする","引数":{"value":"検査する値","name":"エラー文に使う引数名","minimum":"許す最小値"},"戻り値":"なし（問題があれば例外）","エラー":{"TypeError":"int 以外、または bool","ValueError":"下限未満"}}
def _require_int(value, name: str, minimum: int) -> None:
    # bool は int の部分類なので、int 判定の前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")
    # 下限未満は仕様外の値として例外にする
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")


# {"責務":"画像の大きさを KB または MB の表示にする","処理":"型と範囲を検査し、1 MB 未満は KB、1 MB 以上は MB にして小数 1 桁で整形する","引数":{"size_bytes":"画像の大きさ（int、バイト、0 以上）"},"戻り値":"「N.N KB」または「N.N MB」の形の文字列","エラー":{"TypeError":"size_bytes が int 以外、または bool","ValueError":"size_bytes が 0 未満"}}
def neo_chat_image_size_text(size_bytes: int) -> str:
    # 型と範囲を先に確かめる
    _require_int(size_bytes, "size_bytes", 0)
    # 1 MB 以上は MB 表示、それ未満は KB 表示にする
    if size_bytes >= _MB:
        return f"{size_bytes / _MB:.1f} MB"
    return f"{size_bytes / _KB:.1f} KB"
