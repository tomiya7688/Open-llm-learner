# 判断: 純粋関数。副作用なし。


# {"責務": "文の長さが上限以下かを検査する", "処理": "長さと上限の型と範囲を確かめ、上限を超えたら問題を1件積む", "引数": {"length": "文の長さ（字数、int 0 以上）", "limit": "上限（int 1 以上）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]}", "エラー": {"TypeError": "int 以外、または bool", "ValueError": "length が 0 未満、または limit が 1 未満"}}
def neo_style_guide_check(length: int, limit: int) -> dict:
    # bool は int の部品なので、型判定の前に明示的に弾く
    if isinstance(length, bool) or not isinstance(length, int):
        raise TypeError("length は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 字数は 0 以上、上限は 1 以上と仕様で定める
    if length < 0:
        raise ValueError("length は 0 以上にしてください")
    if limit < 1:
        raise ValueError("limit は 1 以上にしてください")
    problems = []
    # 上限と等しい長さは許容するため、超えた場合だけ問題にする
    if length > limit:
        problems.append("文が長い")
    return {"ok": not problems, "problems": problems}
