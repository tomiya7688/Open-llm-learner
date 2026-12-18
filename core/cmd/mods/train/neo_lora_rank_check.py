# 判断: ランクの範囲（1〜256、両端を含む）外は例外にせず ok=False と problems で報告する。型違い（bool を含む）だけは TypeError にする。


# LoRA のランクの許容範囲（両端を含む）
_MIN_RANK = 1
_MAX_RANK = 256


# {"責務": "LoRA のランクが 1〜256 の int かを検査する", "処理": "bool と int 以外を TypeError にする。int なら範囲内か確認し、範囲外は「ランクの範囲外」を problems に入れる", "引数": {"rank": "LoRA のランク。1〜256 の int を想定する"}, "戻り値": {"ok": "範囲内なら True", "problems": "問題の一覧（ok のときは空）"}, "エラー": {"TypeError": "rank が int でない、または bool"}}
def neo_lora_rank_check(rank: int) -> dict:
    # 型が違う値は範囲の判定に進めないため、先に例外にする
    if isinstance(rank, bool) or not isinstance(rank, int):
        raise TypeError("rank は int で指定してください")
    # 範囲内なら問題なし、範囲外なら問題を1件入れる
    if _MIN_RANK <= rank <= _MAX_RANK:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ランクの範囲外"]}
