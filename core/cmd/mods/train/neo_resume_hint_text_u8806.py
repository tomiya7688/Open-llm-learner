# 判断: 再開できる時点のステップは int の 0 以上とする。0 は最初からの開始を表し、1 以上は「ステップ N から再開できます」とする。負の値は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "再開できる時点のステップを日本語の一行にする", "処理": "step が 0 なら「最初から開始します」、1 以上なら「ステップ N から再開できます」の文を返す", "引数": {"step": "再開できる時点のステップ。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "step が int でない（bool を含む）", "ValueError": "step が負"}}
def neo_resume_hint_text_u8806(step: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    # 範囲を確認する
    if step < 0:
        raise ValueError("step は 0 以上である必要があります")
    # 0 は最初からの開始として扱う
    if step == 0:
        return "最初から開始します"
    return f"ステップ {step} から再開できます"
