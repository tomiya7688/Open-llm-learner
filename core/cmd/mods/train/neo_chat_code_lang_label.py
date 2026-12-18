# 判断: 純粋関数。副作用なし。


# {"責務":"コードの言語名を表示用の名前にする","処理":"前後の空白を除き、空なら「不明」、英数字・記号の 16 字以下なら小文字にする","引数":"lang はコードの言語名（str）","戻り値":"表示用の言語名（str）","エラー":"str 以外は TypeError、英数字・記号以外や 16 字を超える名前は ValueError"}
def neo_chat_code_lang_label(lang: str) -> str:
    # 型が違う値は言語名として扱わず、型エラーにする
    if not isinstance(lang, str):
        raise TypeError("lang は str で指定してください")
    name = lang.strip()
    # 言語名が無い時は不明にする
    if name == "":
        return "不明"
    if len(name) > 16:
        raise ValueError("言語名は 16 字以下で指定してください")
    # 英数字・記号（空白と制御文字を除く ASCII）だけを許す
    if not all("!" <= ch <= "~" for ch in name):
        raise ValueError("言語名は英数字・記号で指定してください")
    return name.lower()
