# 判断: 残りが 0 のときは「ウォームアップ完了」とし、件数の桁区切りは行わない（仕様の表示例に合わせる）。負は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "残りのウォームアップステップ数を表示用の一行にする", "処理": "remaining が 0 なら「ウォームアップ完了」、1 以上なら「残り N ステップ」を返す", "引数": {"remaining": "残りのウォームアップステップ数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "remaining が int でない（bool を含む）", "ValueError": "remaining が負"}}
def warmup_remaining_text(remaining: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(remaining, bool) or not isinstance(remaining, int):
        raise TypeError("remaining は int で指定してください")
    # 値の範囲を確認する
    if remaining < 0:
        raise ValueError("remaining は 0 以上である必要があります")
    # 残りが無ければ完了と表示する
    if remaining == 0:
        return "ウォームアップ完了"
    return f"残り {remaining} ステップ"
