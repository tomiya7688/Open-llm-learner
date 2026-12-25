"""研究モジュールの共通基準（Issue #147）を検査する純粋な関数群です。

仕様（spec）の辞書を受け取り、基準を満たさない点を日本語の文字列として返します。
標準ライブラリだけを使い、ファイルや外部の状態には触れません。
"""

# 仕様に必ず必要なキー名の一覧です。型の検査は各 _check_ 関数が行います。
_REQUIRED_KEYS = ("name", "inputs", "outputs", "tests", "design_doc")


# {"責務":"研究モジュールの仕様が共通基準を満たすかを検査する","処理":["spec が dict かを確かめ、dict でなければ TypeError にする","必須キーの有無と型を順に調べ、問題を日本語の文字列にして集める","design_doc が .md で終わるかを調べる"],"引数":{"spec":"name・inputs・outputs・tests・design_doc を持つ dict"},"戻り値":"問題の日本語文字列のリスト。空リストなら基準を満たす","エラー":"spec が dict でない時は TypeError。それ以外の不備は例外にせず問題として返す"}
def check_spec(spec):
    # spec の型を先に確かめる。dict 以外は検査の対象にできない
    if not isinstance(spec, dict):
        raise TypeError("spec は dict にしてください。")
    problems = []
    # 必須キーの有無を確かめる。欠けているキーは問題として記録する
    for key in _REQUIRED_KEYS:
        if key not in spec:
            problems.append(f"{key} がありません。")
    if "name" in spec:
        problems.extend(_check_name(spec["name"]))
    if "inputs" in spec:
        problems.extend(_check_str_list("inputs", spec["inputs"]))
    if "outputs" in spec:
        problems.extend(_check_str_list("outputs", spec["outputs"]))
    if "tests" in spec:
        problems.extend(_check_tests(spec["tests"]))
    if "design_doc" in spec:
        problems.extend(_check_design_doc(spec["design_doc"]))
    return problems


# {"責務":"name が空でない文字列かを調べる","処理":["文字列でなければ型の問題を返す","空または空白だけなら空の問題を返す"],"引数":{"value":"name の値"},"戻り値":"問題の文字列のリスト","エラー":"例外は出さない"}
def _check_name(value):
    # name は文字列で、空白を除いて 1 文字以上必要
    if not isinstance(value, str):
        return ["name は文字列にしてください。"]
    if value.strip() == "":
        return ["name は空にできません。"]
    return []


# {"責務":"inputs や outputs が文字列のリストかを調べる","処理":["値がリストかを確かめる","各要素が文字列かを確かめる"],"引数":{"key":"キー名","value":"検査する値"},"戻り値":"問題の文字列のリスト","エラー":"例外は出さない"}
def _check_str_list(key, value):
    # リストでなければ型の問題として返す
    if not isinstance(value, list):
        return [f"{key} はリストにしてください。"]
    problems = []
    # 要素ごとに文字列かを確かめ、最初の不備の位置を伝える
    for index, item in enumerate(value):
        if not isinstance(item, str):
            problems.append(f"{key} の {index} 番目は文字列にしてください。")
    return problems


# {"責務":"tests が 1 以上の整数かを調べる","処理":["bool を除く整数かを確かめる","1 未満なら範囲の問題を返す"],"引数":{"value":"tests の値"},"戻り値":"問題の文字列のリスト","エラー":"例外は出さない"}
def _check_tests(value):
    # bool は int の仲間だが、件数としては扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        return ["tests は整数にしてください。"]
    if value < 1:
        return ["tests は 1 以上にしてください。"]
    return []


# {"責務":"design_doc が設計書の .md ファイル名かを調べる","処理":["文字列かを確かめる",".md で終わるかを確かめる"],"引数":{"value":"design_doc の値"},"戻り値":"問題の文字列のリスト","エラー":"例外は出さない"}
def _check_design_doc(value):
    # 文字列でなければ型の問題。文字列なら拡張子を確かめる
    if not isinstance(value, str):
        return ["design_doc は文字列にしてください。"]
    if not value.endswith(".md"):
        return ["design_doc は .md で終わるパスにしてください。"]
    return []


# {"責務":"研究モジュールの実行結果が副作用を持たないかを判定する","処理":["結果が dict かを確かめる","side_effect という名前のキーがないかを確かめる","値に呼び出し可能なものがないかを確かめる"],"引数":{"result":"モジュールの戻り値"},"戻り値":"副作用の疑いがなければ True、そうでなければ False","エラー":"例外は出さない。dict でなければ False を返す"}
def is_pure_result(result):
    # dict 以外は結果の形が決まらないので、純粋とは判定しない
    if not isinstance(result, dict):
        return False
    # 副作用を示す名前のキーがあれば純粋ではない
    if "side_effect" in result:
        return False
    # 関数やクラスを値に持つ結果は、後から呼び出されて副作用を起こしうる
    for value in result.values():
        if callable(value):
            return False
    return True


# {"責務":"複数の仕様をまとめて検査し、件数と問題の一覧を返す","処理":["specs がリストかを確かめる","各仕様を check_spec で検査する","問題がない件数を数え、問題のある仕様だけを名前ごとに集める"],"引数":{"specs":"仕様の dict のリスト"},"戻り値":"total・ok・problems を持つ dict。problems は名前から問題のリストへの dict","エラー":"specs がリストでない時、または要素が dict でない時は TypeError"}
def summarize_specs(specs):
    # 全体の形を先に確かめる。リストでなければ件数を数えられない
    if not isinstance(specs, list):
        raise TypeError("specs は list にしてください。")
    ok = 0
    problems = {}
    # 仕様を 1 件ずつ検査する。名前が無効な仕様は番号で区別する
    for index, spec in enumerate(specs):
        found = check_spec(spec)
        if not found:
            ok += 1
            continue
        label = _label_for(spec, index)
        problems.setdefault(label, []).extend(found)
    return {"total": len(specs), "ok": ok, "problems": problems}


# {"責務":"問題一覧の見出しに使う名前を決める","処理":["name が空でない文字列ならそれを使う","そうでなければ番号付きの仮の名前を使う"],"引数":{"spec":"仕様の dict","index":"リスト内の位置"},"戻り値":"見出しに使う文字列","エラー":"例外は出さない"}
def _label_for(spec, index):
    # 名前が有効な文字列なら、そのまま見出しに使う
    name = spec.get("name")
    if isinstance(name, str) and name.strip() != "":
        return name
    # 名前がない仕様は、一覧で探せるように位置を付けて区別する
    return f"(無名 #{index})"
