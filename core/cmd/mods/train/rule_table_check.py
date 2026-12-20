"""文書ルール（言語ルール・文書ルールを学習データにする時の規則表）を検査する純粋関数を提供するモジュール。

画面・学習本体からは呼び出さず、規則表の形と整合性だけを単体で検査する。
標準ライブラリのみに依存する。
"""


# check_rule_table
# {
#   "責務": "文書ルールの規則表を検査し、問題点を日本語の短い文の一覧として返す。",
#   "処理": [
#     "rules が list でなければ ValueError にする。",
#     "各要素が dict でなければ ValueError にする。",
#     "各規則の id が空でない文字列で、他の規則と重複しないことを調べる。",
#     "text が空でない文字列であることを調べる。",
#     "examples と counterexamples が 1 件以上の list で、各要素が空でない文字列であることを調べる。",
#     "examples と counterexamples に同じ文があれば矛盾として検出する。",
#     "問題が 1 つでもあれば ok を False にして errors に入れる。"
#   ],
#   "引数": {
#     "rules": "規則の list。各要素は {\"id\": str, \"text\": str, \"examples\": [str], \"counterexamples\": [str]} の dict。"
#   },
#   "戻り値": {
#     "ok": "問題が 1 つもなければ True、あれば False。",
#     "errors": "問題点を日本語の短い文で並べた list。問題がなければ空の list。"
#   },
#   "副作用": "なし。引数の rules とその要素は変更しない。",
#   "エラー": {
#     "ValueError": "rules が list でない、または要素が dict でない場合。それ以外の不正は errors に入れて ok を False にする。"
#   },
#   "補足": "文の比較は前後の空白を除いてから行う。規則の位置は 1 始まりの番号で示し、id が文字列なら id も添える。"
# }
def check_rule_table(rules: list[dict]) -> dict:
    # 規則表そのものの型を先に確かめ、形が違えば例外にする。
    if not isinstance(rules, list):
        raise ValueError("rules は list で指定してください")
    for index, rule in enumerate(rules, start=1):
        if not isinstance(rule, dict):
            raise ValueError(f"規則 {index} は dict で指定してください")

    errors: list[str] = []
    # 既に見た id と、重複として報告済みの id を覚える。
    seen_ids: set[str] = set()
    reported_duplicates: set[str] = set()

    for index, rule in enumerate(rules, start=1):
        # 報告文に使う名前。id が文字列ならそれを、そうでなければ番号だけを使う。
        rule_id = rule.get("id")
        label = f"規則 {index}（id: {rule_id}）" if isinstance(rule_id, str) else f"規則 {index}"

        # id は空でない文字列で、一覧の中で一意でなければならない。
        if not isinstance(rule_id, str) or rule_id.strip() == "":
            errors.append(f"{label}: id が空です。")
        elif rule_id in seen_ids:
            if rule_id not in reported_duplicates:
                errors.append(f"id「{rule_id}」が重複しています。")
                reported_duplicates.add(rule_id)
        else:
            seen_ids.add(rule_id)

        # text は空でない文字列でなければならない。
        text = rule.get("text")
        if not isinstance(text, str) or text.strip() == "":
            errors.append(f"{label}: text が空です。")

        # examples と counterexamples は、どちらも 1 件以上の文字列の list でなければならない。
        examples = _check_sentence_list(rule.get("examples"), "examples", label, errors)
        counterexamples = _check_sentence_list(
            rule.get("counterexamples"), "counterexamples", label, errors
        )

        # 同じ文が正例と反例の両方に現れたら、規則の矛盾として検出する。
        if examples and counterexamples:
            conflicts = sorted(set(examples) & set(counterexamples))
            for sentence in conflicts:
                errors.append(f"{label}: 「{sentence}」が examples と counterexamples の両方にあります（矛盾）。")

    return {"ok": not errors, "errors": errors}


# _check_sentence_list
# {
#   "責務": "examples または counterexamples の値を検査し、空でない文字列の list として取り出す。",
#   "処理": [
#     "値が list でなければ、型の誤りを errors に入れて空の list を返す。",
#     "値が空の list なら、1 件以上必要だと errors に入れる。",
#     "各要素が空でない文字列であることを確かめ、問題があれば errors に入れる。",
#     "問題のない要素だけを前後の空白を除いて返す。"
#   ],
#   "引数": {
#     "value": "検査する値（examples または counterexamples の値そのもの）。",
#     "field_name": "報告文に使う項目名（\"examples\" または \"counterexamples\"）。",
#     "label": "報告文の先頭に付ける規則の名前。",
#     "errors": "問題点を追加していく list。この関数の中で追記される。"
#   },
#   "戻り値": {
#     "sentences": "問題のない文を前後の空白を除いて並べた list。問題があっても取り出せた分だけ入る。"
#   },
#   "副作用": "引数 errors の末尾に問題点の文を追加する。",
#   "エラー": "ValueError は送出しない。問題は errors に入れる。",
#   "補足": "値が None の場合も list でないものとして扱う。"
# }
def _check_sentence_list(value, field_name: str, label: str, errors: list[str]) -> list[str]:
    # list でなければ、型の誤りとして報告して終わる。
    if not isinstance(value, list):
        errors.append(f"{label}: {field_name} は 1 件以上の list で指定してください。")
        return []
    if len(value) == 0:
        errors.append(f"{label}: {field_name} が 0 件です。1 件以上必要です。")
        return []

    # 各要素を確かめ、問題のない文だけを集める。
    sentences: list[str] = []
    for position, item in enumerate(value, start=1):
        if not isinstance(item, str) or item.strip() == "":
            errors.append(f"{label}: {field_name} の {position} 件目が空です。")
            continue
        sentences.append(item.strip())
    return sentences


# check_rule_rows
# {
#   "責務": "規則表の各行に「規則の種類」「対象」「内容」が揃っているかを検査し、欠けている項目を日本語の説明文の一覧として返す。",
#   "処理": [
#     "rows が list でなければ ValueError にする。",
#     "各行が dict でなければ ValueError にする。",
#     "行ごとに 規則の種類（rule_kind）・対象（target）・内容（content）の順に項目を確かめる。",
#     "項目が無い、None、または前後の空白を除いて空になる文字列なら、「N行目: 〇〇が空です」を追加する。"
#   ],
#   "引数": {
#     "rows": "規則表の行の list。各要素は {\"rule_kind\": str, \"target\": str, \"content\": str} の dict。"
#   },
#   "戻り値": {
#     "problems": "問題のある項目の説明文の list。問題が無ければ空の list。"
#   },
#   "副作用": "なし。引数の rows とその要素は変更しない。",
#   "エラー": {
#     "ValueError": "rows が list でない、または要素が dict でない場合。"
#   },
#   "補足": "N は 1 始まりの行番号。項目の名前は日本語（規則の種類・対象・内容）で示す。文字列以外の値は空として扱う。"
# }
def check_rule_rows(rows: list[dict]) -> list[str]:
    # 行の一覧そのものの型を先に確かめ、形が違えば例外にする。
    if not isinstance(rows, list):
        raise ValueError("rows は list で指定してください")
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValueError(f"行 {index} は dict で指定してください")

    # 項目のキー名と、説明文に使う日本語の名前の対応（確かめる順にする）。
    fields = [("rule_kind", "規則の種類"), ("target", "対象"), ("content", "内容")]
    problems: list[str] = []
    for row_number, row in enumerate(rows, start=1):
        for key, label in fields:
            # 文字列で、前後の空白を除いても中身が残るものだけを有効な値とする。
            value = row.get(key)
            if not isinstance(value, str) or value.strip() == "":
                problems.append(f"{row_number}行目: {label}が空です")
    return problems
