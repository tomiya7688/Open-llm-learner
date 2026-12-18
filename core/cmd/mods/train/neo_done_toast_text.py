# 判断: 作業名は前後の空白を含めてそのまま使う。空文字と空白のみは ValueError、型違い（bool を含む）は TypeError とする。
# {"責務": "完了した作業名から完了通知の文言を作る", "処理": "作業名の後ろに「 が完了しました」を付けた文字列を返す", "引数": {"task_name": "完了した作業名（str）。空でない文字列"}, "戻り値": "完了通知の文字列", "エラー": {"TypeError": "task_name が str でない（bool を含む）", "ValueError": "task_name が空文字、または空白のみ"}}
def neo_done_toast_text(task_name: str) -> str:
    # 型を先に確認する（bool は str ではないが念のため明示的に拒否する）
    if isinstance(task_name, bool) or not isinstance(task_name, str):
        raise TypeError("task_name は str で指定してください")
    # 空の作業名では通知の意味がないため拒否する
    if task_name.strip() == "":
        raise ValueError("task_name は空でない文字列である必要があります")
    return f"{task_name} が完了しました"
