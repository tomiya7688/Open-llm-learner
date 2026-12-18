# 判断: 純粋関数。副作用なし。
# {"責務":"ウォームアップのステップ数が総ステップ以内かを検査する","処理":"warmup_steps が total_steps 以下なら ok にする。超えたら problems に「ウォームアップが長すぎる」を 1 件入れる","引数":{"warmup_steps":"ウォームアップのステップ数。0 以上の int（bool は不可）","total_steps":"総ステップ数。1 以上の int（bool は不可）"},"戻り値":"ok（bool）と problems（list[str]）を持つ辞書","エラー":{"TypeError":"warmup_steps または total_steps が int でない（bool を含む）","ValueError":"warmup_steps が負、または total_steps が 1 未満"}}
def neo_warmup_steps_check(warmup_steps: int, total_steps: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(warmup_steps, bool) or not isinstance(warmup_steps, int):
        raise TypeError("warmup_steps は int で指定してください")
    if isinstance(total_steps, bool) or not isinstance(total_steps, int):
        raise TypeError("total_steps は int で指定してください")
    # 値の範囲を確認する
    if warmup_steps < 0:
        raise ValueError("warmup_steps は 0 以上である必要があります")
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上である必要があります")
    # 総ステップ以下なら ok、超えたら問題を入れる
    if warmup_steps <= total_steps:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ウォームアップが長すぎる"]}
