# 判断: 純粋関数。副作用なし。


# {"責務": "ショートカットの表示文を作る", "処理": "前後の空白を取り、空でなければ「キー: 名前」の形にする", "引数": {"shortcut": "ショートカット（str）"}, "戻り値": "「キー: 名前」の形の表示文（str）", "エラー": {"TypeError": "str 以外", "ValueError": "空白だけの時"}}
def neo_chat_keyboard_shortcut_text(shortcut: str) -> str:
    # str 以外は型エラーにする
    if not isinstance(shortcut, str):
        raise TypeError("shortcut は str で指定してください")
    # 前後の空白を取る
    trimmed = shortcut.strip()
    # 空白だけなら表示できないため値エラーにする
    if trimmed == "":
        raise ValueError("shortcut は空白以外の文字を含めてください")
    # 「キー: 名前」の形にして返す
    return "キー: " + trimmed
