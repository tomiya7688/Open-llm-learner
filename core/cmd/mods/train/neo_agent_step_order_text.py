# 判断: 純粋関数。副作用なし。
# 手順の数を「手順 N 件」の文にする（U9246）。0 件のときは「手順なし」にする。

# {"責務":"手順の数を表示用の文にする","処理":"0 件なら「手順なし」、1 件以上なら「手順 N 件」の形にする","引数":"count: 手順の数（int、0 以上）","戻り値":"「手順 N 件」または「手順なし」の str","エラー":"TypeError: int でない、または bool の場合。ValueError: count が負の場合"}
def neo_agent_step_order_text(count: int) -> str:
    # 型を先に確認する（bool は int の一種だが拒否する）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 0 件は「手順なし」、それ以外は件数を入れる
    if count == 0:
        return "手順なし"
    return f"手順 {count} 件"
