# 判断: 純粋関数。副作用なし。
# {"責務":"履歴の題名を表示用に整える","処理":"前後の空白を除き、空なら「無題」、40 字を超えたら先頭 40 字と「…」にする","引数":{"title":"履歴の題名（str）"},"戻り値":"表示用の題名 str","エラー":{"TypeError":"title が str 以外"}}
def neo_history_title_text(title: str) -> str:
    # 型が違う時は内容を解釈せず TypeError にする
    if not isinstance(title, str):
        raise TypeError("題名は文字列で指定してください")
    # 前後の空白は表示に不要なので先に除く
    trimmed = title.strip()
    # 空の題名は代わりの表示名を使う
    if trimmed == "":
        return "無題"
    # 40 字以内はそのまま返す
    if len(trimmed) <= 40:
        return trimmed
    # 40 字を超える分は「…」で切り、表示幅を揃える
    return trimmed[:40] + "…"
