# 判断: 純粋関数。副作用なし。
# 画像の縦横比を表示名に変える。

# 対応する縦横比と表示名の対応表
ASPECT_LABELS = {
    "1:1": "正方形",
    "4:3": "横長 4:3",
    "16:9": "ワイド 16:9",
    "3:4": "縦長 3:4",
    "9:16": "縦長 9:16",
}


# {"責務":"画像の縦横比を表示名に変える","処理":"str 以外を TypeError にし、対応表から表示名を返す。対応表にない値は ValueError にする","引数":{"aspect":"縦横比の文字列（1:1・4:3・16:9・3:4・9:16 のいずれか）"},"戻り値":"表示名（str）","エラー":{"TypeError":"aspect が str 以外","ValueError":"対応していない縦横比"}}
def neo_chat_image_aspect_label(aspect: str) -> str:
    # 型を先に確かめ、不正な値で対応表を引かない
    if not isinstance(aspect, str):
        raise TypeError("aspect は str で指定してください")
    # 対応表にない縦横比は仕様外として例外にする
    if aspect not in ASPECT_LABELS:
        raise ValueError("aspect は 1:1・4:3・16:9・3:4・9:16 のいずれかで指定してください")
    return ASPECT_LABELS[aspect]
