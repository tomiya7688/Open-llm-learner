# 判断: 手順数は int のみ受け付け、成否は bool のみ受け付ける。bool 以外の成否と、bool を含む手順数は TypeError とし、負の手順数は ValueError とする。


# {"責務": "手順の実行結果を日本語の表示文字列にする", "処理": "手順数と成否の型と範囲を確認し、成功なら「N 手順、成功」、失敗なら「N 手順、失敗」の形で返す", "引数": {"steps": "手順数。0 以上の int", "ok": "成否。True なら成功、False なら失敗"}, "戻り値": "「N 手順、成功」または「N 手順、失敗」形式の文字列", "エラー": {"TypeError": "steps が int でない（bool を含む）、または ok が bool でない", "ValueError": "steps が負"}}
def neo_step_result_text(steps: int, ok: bool) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise TypeError("steps は int で指定してください")
    if not isinstance(ok, bool):
        raise TypeError("ok は bool で指定してください")
    # 範囲を確認する
    if steps < 0:
        raise ValueError("steps は 0 以上である必要があります")
    result = "成功" if ok else "失敗"
    return f"{steps} 手順、{result}"
