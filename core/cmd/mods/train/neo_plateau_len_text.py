# 判断: 停滞区間の長さは 0 以上の int のみ受け付ける。0 は「停滞 0 ステップ」と表示し、負と型違い（bool を含む）は不正とする。
# {"責務": "停滞したステップ数を表示用の一行文字列にする", "処理": "steps をそのまま「停滞 N ステップ」の形に埋めて返す", "引数": {"steps": "停滞した区間の長さ。0 以上の int（bool は不可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "steps が int でない（bool を含む）", "ValueError": "steps が負"}}
def plateau_len_text(steps: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise TypeError("steps は int で指定してください")
    # 負の長さは意味を持たないので拒否する
    if steps < 0:
        raise ValueError("steps は 0 以上である必要があります")
    return f"停滞 {steps} ステップ"
