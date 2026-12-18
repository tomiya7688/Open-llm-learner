# 判断: 純粋関数。副作用なし。
# {"責務":"予算の残りが 0 以上かを確認し、問題点を一覧にする","処理":"float 型を確認し、負（または nan）なら問題点を problems に入れて ok を false にする","引数":{"value":"予算の残り（float）"},"戻り値":{"ok":"0 以上なら true、それ以外は false","problems":"問題点の文字列の一覧（問題がなければ空）"},"エラー":{"TypeError":"value が float でない場合（int と bool を含む）"}}
def neo_agent_budget_money_check(value):
    # 型を確認する（int と bool は float として扱わず拒否する）
    if not isinstance(value, float) or isinstance(value, bool):
        raise TypeError("value は float である必要があります")
    # 0 以上でなければ問題点として記録する（nan も 0 以上ではない扱い）
    problems = []
    if not (value >= 0):
        problems.append("予算の残りは 0 以上である必要があります")
    return {"ok": len(problems) == 0, "problems": problems}
