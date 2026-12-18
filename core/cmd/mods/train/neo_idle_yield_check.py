# 判断: 純粋関数。副作用なし。

# 問題の文言（資源を争う時に出す）
_PROBLEM_CONTENTION = "他の作業と資源を争う"


# {"責務":"他の作業が要求している時に学習が譲るかを検査する","処理":"両引数の bool 型を確認する。他の作業が要求中で、学習が譲らない設定の時だけ問題を1件入れる","引数":{"other_requested":"他の作業が要求中か（bool）","yields":"学習が譲るか（bool）"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"引数のどれかが bool でない"}}
def neo_idle_yield_check(other_requested: bool, yields: bool) -> dict:
    # 両方の引数を先に型確認する（int 等は受け付けない）
    for name, value in (("other_requested", other_requested), ("yields", yields)):
        if not isinstance(value, bool):
            raise TypeError(f"{name} は bool で指定してください")
    # 要求中に譲らないと資源を奪い合うため、問題として返す
    problems = []
    if other_requested and not yields:
        problems.append(_PROBLEM_CONTENTION)
    return {"ok": not problems, "problems": problems}
