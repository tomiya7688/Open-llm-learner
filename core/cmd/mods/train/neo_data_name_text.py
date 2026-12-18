# 判断: 純粋関数。副作用なし。


# {"責務":"データセットの名前を「データ: 名前」の表示文字列にする","処理":"str か確かめ、前後の空白を取り、空白だけなら ValueError にし、残りを「データ: 名前」の形にする","引数":{"name":"データセットの名前（str）"},"戻り値":"表示文字列（str）","エラー":{"TypeError":"name が str でない","ValueError":"前後の空白を取ると空になる（空白だけ）"}}
def neo_data_name_text(name: str) -> str:
    # 型を先に確かめる
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 前後の空白を取り除く
    stripped = name.strip()
    if stripped == "":
        raise ValueError("name は空白以外の文字を含めてください")
    return f"データ: {stripped}"
