# 判断: 純粋関数。副作用なし。
# {"責務":"予算の残りを「残り N.NN ドル」の表示文字列にする","処理":"float 型と 0 以上を確認し、小数第 2 位までの表示文字列を作る","引数":{"value":"予算の残り（float、0 以上）"},"戻り値":"「残り N.NN ドル」の str","エラー":{"TypeError":"value が float でない場合（int と bool を含む）","ValueError":"value が負、または nan の場合"}}
def neo_agent_budget_money_text(value):
    # 型を確認する（int と bool は float として扱わず拒否する）
    if not isinstance(value, float) or isinstance(value, bool):
        raise TypeError("value は float である必要があります")
    # 0 以上でなければ拒否する（nan も 0 以上ではないため拒否される）
    if not (value >= 0):
        raise ValueError("予算の残りは 0 以上である必要があります")
    return f"残り {value:.2f} ドル"
