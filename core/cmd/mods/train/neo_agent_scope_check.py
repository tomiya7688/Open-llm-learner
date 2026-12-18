# 判断: 純粋関数。副作用なし。
# {"責務":"エージェントの操作の対象が許可の一覧に含まれるかを確かめる","処理":"target と allowed の型を確かめ、allowed に target が無ければ問題「範囲外の対象」を入れる","引数":"target は操作の対象（str）、allowed は許可の一覧（list[str]）","戻り値":"{\"ok\": 許可の一覧に含まれれば True, \"problems\": 問題の一覧（日本語の文字列）}","エラー":"target が str でない、allowed が list でない、または allowed の要素が str でない時は TypeError"}
def neo_agent_scope_check(target: str, allowed: list) -> dict:
    # 型を先に確認する（対象は文字列、許可は文字列の一覧）
    if not isinstance(target, str):
        raise TypeError("target は str で指定してください")
    if not isinstance(allowed, list):
        raise TypeError("allowed は list で指定してください")
    # 一覧の中身が全て文字列かを確かめる
    for item in allowed:
        if not isinstance(item, str):
            raise TypeError("allowed の要素は str で指定してください")
    # 許可の一覧に無い対象は問題に加える
    problems = []
    if target not in allowed:
        problems.append("範囲外の対象")
    return {"ok": not problems, "problems": problems}
