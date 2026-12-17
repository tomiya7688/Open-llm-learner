# 判断: 再開位置の範囲外は例外にせず、{ok, problems} で返す。総ステップが 1 未満は引数の範囲違いとして ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "再開ステップが学習の範囲内かを検査する", "処理": "両引数の型と総ステップの範囲を確かめ、再開ステップが 0 以上 総ステップ以下か判定して結果の dict を返す", "引数": {"resume_step": "再開するステップ位置（int）", "total_steps": "総ステップ数（1 以上の int）"}, "戻り値": "範囲内なら {\"ok\": true, \"problems\": []}、範囲外なら {\"ok\": false, \"problems\": [\"再開位置が範囲外\"]}", "副作用": "なし", "エラー": {"TypeError": "resume_step または total_steps が int でない（bool を含む）", "ValueError": "total_steps が 1 未満"}}
def resume_step_check(resume_step: int, total_steps: int) -> dict:
    # 型を先に確かめる（bool は int の一種だが不正なので除く）
    if isinstance(resume_step, bool) or not isinstance(resume_step, int):
        raise TypeError("resume_step は int で指定してください")
    if isinstance(total_steps, bool) or not isinstance(total_steps, int):
        raise TypeError("total_steps は int で指定してください")
    # 総ステップの範囲を確かめる
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上である必要があります")
    # 0 以上 総ステップ以下なら範囲内とする
    if 0 <= resume_step <= total_steps:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["再開位置が範囲外"]}
