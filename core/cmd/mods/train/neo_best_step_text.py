# 判断: 未指定や数値以外は TypeError。bool も小数（1200.0）も TypeError とする（歩数は整数だけを受け付ける）。負の値は ValueError とする。


# {"責務": "ステップ数の型を検査する", "処理": "bool と int 以外を TypeError で弾き、int はそのまま返す", "引数": {"value": "検査する値"}, "戻り値": "検査を通った int", "エラー": {"TypeError": "value が int 以外、または bool"}}
def _as_int_step(value) -> int:
    # bool は int のサブクラスなので、整数判定より前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("ステップ数は int で指定してください")
    # 小数の 1200.0 は整数ではないため、ここで型違いとして弾く（丸めて通すことはしない）
    return value


# {"責務": "ステップ数が 0 以上か検査する", "処理": "負の値を ValueError で弾く", "引数": {"value": "検査済みの int"}, "戻り値": "なし（問題があれば例外）", "エラー": {"ValueError": "0 未満の値"}}
def _check_step_range(value: int) -> None:
    # 歩数は数えた結果なので負にはならない。負の値は入力の誤りとして扱う
    if value < 0:
        raise ValueError("ステップ数は 0 以上である必要があります")


# {"責務": "最良ステップ数を3桁区切りの表示行にする", "処理": "型と範囲を検査し、3桁区切りの「最良 1,200 歩」を作る", "引数": {"step": "ステップ数。0 以上の int（bool は不可）"}, "戻り値": "「最良 X 歩」の形の文字列（1000 以上は 3 桁区切り）", "エラー": {"TypeError": "step が int 以外、または bool", "ValueError": "step が負"}}
def neo_best_step_text(step: int) -> str:
    # 型を先に、範囲を後に検査し、不正な値を表示に渡さない
    value = _as_int_step(step)
    _check_step_range(value)
    # 3 桁区切りは Python の書式指定 ',' を使う。ロケールに依存せず常に同じ結果になる
    # 0 から 999 までは区切りが付かず、そのまま数字を並べて表示する
    return f"最良 {value:,} 歩"
