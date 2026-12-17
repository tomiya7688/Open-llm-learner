# 判断: key または value が空（空白のみを含む場合も含む）なら ValueError とする。改行は空白 1 つに置き換えて一行に収め、前後の空白は取り除く。未指定（None）や数値は暗黙変換せず TypeError とする。


# {"責務": "キーと値からモデルカードの「- キー: 値」という一行を作る", "処理": "key と value の改行を空白に置き換え、前後の空白を除いてから空でないことを確かめ、「- キー: 値」を組み立てる", "引数": {"key": "項目名の str。空白以外の文字を 1 つ以上含むこと", "value": "項目の値の str。空白以外の文字を 1 つ以上含むこと"}, "戻り値": "「- キー: 値」の一行文字列（末尾に改行はない）", "エラー": {"TypeError": "key または value が str でない（bool や数値も含む）", "ValueError": "key または value が空、または空白だけである"}}
def neo_model_card_line_text(key: str, value: str) -> str:
    # 型を先に確認する。数値や None を str() で変換すると、誤った値が表に載ってしまうため
    if not isinstance(key, str) or not isinstance(value, str):
        raise TypeError("key と value は str で指定してください")
    # モデルカードの 1 項目は必ず 1 行にする。改行が入ると箇条書きが壊れるため空白に置き換える
    key_line = _to_single_line(key)
    value_line = _to_single_line(value)
    # 空白だけの項目は読み手に意味が伝わらないので拒否する
    # 置き換えと strip の後で判定するため、「\n」だけの値もここで弾かれる
    if key_line == "" or value_line == "":
        raise ValueError("key と value は空でない文字列で指定してください")
    # 区切りの「: 」は値の中の「:」とは区別できないが、仕様どおり値はそのまま残す
    return f"- {key_line}: {value_line}"


def _to_single_line(text: str) -> str:
    # CRLF を先に 1 つの空白にする。CR と LF を別々に置き換えると空白が 2 つになるため
    flat = text.replace("\r\n", " ")
    # 単独の CR と LF も空白にする
    flat = flat.replace("\r", " ").replace("\n", " ")
    # 前後の空白は行の見た目を揃えるため取り除く。中の空白はそのまま残す
    return flat.strip()
