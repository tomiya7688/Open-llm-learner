# 判断: 純粋関数。副作用なし。
# 用語と説明から「用語: 説明」の文字を作る（U9075）。
# どちらかが空なら項目として成り立たないため拒否する。


# {"責務":"引数が文字列か確かめる","処理":["bool を含む非 str を拒否する"],"引数":{"value":"確かめる値","name":"引数名（文言用）"},"戻り値":"なし","エラー":"文字列でない、または bool の時は TypeError"}
def _check_type(value, name):
    # bool は str ではないが、念のため明示して拒否する
    if isinstance(value, bool) or not isinstance(value, str):
        raise TypeError(f"{name} は str で指定してください")


# {"責務":"文字列が空でないか確かめる","処理":["空白だけの文字列も空とみなす","空の時は拒否する"],"引数":{"value":"確かめる文字列（str）","name":"引数名（文言用）"},"戻り値":"なし","エラー":"空（空白だけを含む）の時は ValueError"}
def _check_not_empty(value, name):
    if value.strip() == "":
        raise ValueError(f"{name} は空にできません")


# {"責務":"用語と説明から「用語: 説明」の文字を作る","処理":["用語と説明の型を両方確かめる","用語と説明の空でないことを両方確かめる","「用語: 説明」の形に並べる"],"引数":{"term":"用語（str、空でない）","description":"説明（str、空でない）"},"戻り値":"「用語: 説明」の文字列","エラー":"文字列でない、または bool の時は TypeError。どちらかが空の時は ValueError"}
def neo_glossary_entry_text(term, description):
    # 先に両方の型を確かめ、型の誤りを空の判定より優先する
    _check_type(term, "term")
    _check_type(description, "description")
    _check_not_empty(term, "term")
    _check_not_empty(description, "description")
    return f"{term}: {description}"
