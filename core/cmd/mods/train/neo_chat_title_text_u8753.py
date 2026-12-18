# 判断: 空のタイトルは例外にせず「無題の会話」に置き換える。30 文字を超えたものは 29 文字＋「…」にして全体を 30 文字に収める。
# {"責務": "会話のタイトルを一覧に出せる長さと形にする", "処理": "title の前後の空白を除き、空なら「無題の会話」にする。30 文字を超えたら先頭 29 文字に「…」を付ける", "引数": {"title": "会話のタイトル（str）"}, "戻り値": "表示用のタイトル文字列（30 文字以下）", "エラー": {"TypeError": "title が str でない"}}
def neo_chat_title_text_u8753(title: str) -> str:
    # 型を先に確認する
    if not isinstance(title, str):
        raise TypeError("title は str で指定してください")
    # 前後の空白を除き、空なら既定の名前にする
    trimmed = title.strip()
    if trimmed == "":
        return "無題の会話"
    # 30 文字を超えたら 29 文字＋「…」にする
    if len(trimmed) > 30:
        return trimmed[:29] + "…"
    return trimmed
