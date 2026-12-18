# 判断: 経過日数は 0 なら「今日」、1 なら「昨日」、2 以上は「N 日前」にする。負の日数は ValueError、bool を含む型違いは TypeError とする。
# {"責務": "経過日数を日本語の相対表示にする", "処理": "0 は「今日」、1 は「昨日」、それ以外は「N 日前」の文字列を返す", "引数": {"days": "経過日数（int）。0 以上"}, "戻り値": "相対表示の文字列", "エラー": {"TypeError": "days が int でない（bool を含む）", "ValueError": "days が負"}}
def neo_relative_time_text(days: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(days, bool) or not isinstance(days, int):
        raise TypeError("days は int で指定してください")
    # 負の日数は未来のため拒否する
    if days < 0:
        raise ValueError("days は 0 以上である必要があります")
    # 当日と前日は名前で表示する
    if days == 0:
        return "今日"
    if days == 1:
        return "昨日"
    return f"{days} 日前"
