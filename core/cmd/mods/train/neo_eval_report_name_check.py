# 判断: 純粋関数。副作用なし。
# 評価報告の名前が空白だけでなく、前後の空白を除いて 120 文字以下かを検査する。


# {"責務":"評価報告の名前が使える長さかを検査する","処理":"前後の空白を除いた名前が空でなく、120 文字以下なら ok とする。空白だけや 120 文字を超えた時は問題を入れて返す","引数":{"name":"評価報告の名前。str"},"戻り値":"{\"ok\": true, \"problems\": []} または問題を入れた {\"ok\": false, \"problems\": [...]}","エラー":{"TypeError":"name が str でない"}}
def neo_eval_report_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 前後の空白を除いて、空と長さを確かめる
    stripped = name.strip()
    problems = []
    if stripped == "":
        problems.append("名前が空")
    if len(stripped) > 120:
        problems.append("名前が 120 文字を超える")
    return {"ok": not problems, "problems": problems}
