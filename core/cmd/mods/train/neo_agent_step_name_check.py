# 判断: 純粋関数。副作用なし。

# 手順名の上限の文字数
NAME_MAX_LENGTH = 60


# {"責務":"実行の手順名が空でなく 60 文字以下かを確かめる","処理":"str 型を確認し、空または空白だけでないこと、長さが 60 文字以下であることを調べて、問題の一覧を作る","引数":{"name":"手順名（str）"},"戻り値":{"ok":"問題がなければ true（bool）","problems":"問題の説明の一覧（list of str）"},"エラー":{"TypeError":"引数が str でない（bool を含む）"}}
def neo_agent_step_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    problems = []
    # 空または空白だけの名前は問題とする
    if name.strip() == "":
        problems.append("手順名が空です")
    # 上限を超える長さは問題とする
    if len(name) > NAME_MAX_LENGTH:
        problems.append("手順名が 60 文字を超えています")
    return {"ok": not problems, "problems": problems}
