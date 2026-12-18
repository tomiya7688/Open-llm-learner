# 判断: 純粋関数。副作用なし。
# 用語が空でなく 30 字以下かを確かめ、{"ok", "problems"} の辞書で返す（U9074）。


# {"責務":"用語が空でなく 30 字以下かを確かめる","処理":["型を確かめる","空（空白だけを含む）か、30 字を超えるかを見る","問題があれば「用語が不正」を付けて返す"],"引数":{"term":"用語（str）"},"戻り値":{"ok":"用語が正しければ true","problems":"問題の文のリスト"},"エラー":"文字列でない、または bool の時は TypeError。用語の不備は ValueError ではなく problems に入れる"}
def neo_glossary_term_check(term):
    # 文字列以外は推測せずに拒否する
    if not isinstance(term, str):
        raise TypeError("用語は str で指定してください")
    problems = []
    # 空（空白だけ）または 31 字以上は不正とする
    if term.strip() == "" or len(term) > 30:
        problems.append("用語が不正")
    return {"ok": not problems, "problems": problems}
