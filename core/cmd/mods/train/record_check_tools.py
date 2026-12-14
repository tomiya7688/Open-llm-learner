# 記録の定型項目の検査（U2310）。記録（項目名と値の辞書）が必須項目を満たすか、未知の項目が
# ないか、記録の列に日付の重複がないかを確かめる。必須項目の一覧は利用者が引数で渡し、表は持たない。
# 標準ライブラリだけを使う。
# {"責務":{"module":"記録の必須項目の欠け・未知の項目・日付の重複を検査し、結果と表示文を返す"},
#  "処理":["_is_empty: 値が空（None・空文字・空白のみ）かを判定する","_check_required: 必須項目の一覧を検査して正しい形にする","check_record: 1件の記録の欠けと未知の項目を分けて返す","_date_identity: 日付の値を比較用の鍵にする","check_records: 記録の列を1件ずつ検査し、日付の重複を集める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}


# {"責務":{"_is_empty":"項目の値が空（None・空文字・空白のみ）かを判定する"},
#  "処理":["None を空とする","文字列は前後の空白を除いて空かを見る","その他の値（0 や False を含む）は空としない"],
#  "引数":{"value":"判定する値"},
#  "戻り値":"空なら True、そうでなければ False",
#  "エラー":{}}
def _is_empty(value):
    # None は値がないので空として扱う
    if value is None:
        return True
    # 空文字と空白だけの文字列も、値がないものとして扱う
    if isinstance(value, str):
        return value.strip() == ""
    # 0 や False は値があるので空としない
    return False


# {"責務":{"_check_required":"必須項目の一覧を検査し、重複を除いた順序付きの一覧にする"},
#  "処理":["一覧でない・文字列の場合を拒否する","空の一覧を拒否する","項目名が文字列でない・空の場合を拒否する","同じ項目名は初出の順に一つにする"],
#  "引数":{"required":"必須項目名の一覧"},
#  "戻り値":"重複を除いた項目名のリスト",
#  "エラー":{"ValueError":"一覧でない・空・項目名が不正な場合"}}
def _check_required(required):
    # 文字列は反復すると一文字ずつになるので、一覧として受け付けない
    if isinstance(required, (str, bytes)) or not hasattr(required, "__iter__"):
        raise ValueError("required は項目名の一覧で指定してください")
    names = []
    for name in required:
        # 項目名は空でない文字列でなければならない
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError("required の項目名は空でない文字列で指定してください")
        # 同じ項目名は一度だけ残す（初出の順序を保つ）
        if name not in names:
            names.append(name)
    # 必須項目が一つもないと検査の意味がないので拒否する
    if not names:
        raise ValueError("required は一つ以上の項目名が必要です")
    return names


# {"責務":{"check_record":"1件の記録について、必須項目の欠けと未知の項目を分けて返す"},
#  "処理":["record が辞書かを確かめる","required を検査して正しい形にする","必須項目が無いか空の値のものを missing に集める","required にない項目を unknown に集める","ok と日本語の表示文を作る"],
#  "引数":{"record":"項目名と値の辞書","required":"必須項目名の一覧（空不可）"},
#  "戻り値":"{\"missing\": 欠けた必須項目の一覧, \"unknown\": 未知の項目の一覧, \"ok\": 欠けも未知も無いか, \"display\": 日本語の1行}",
#  "エラー":{"ValueError":"record が辞書でない、または required が空・不正な場合"}}
def check_record(record, required):
    # 記録は項目名と値の辞書でなければ検査できない
    if not isinstance(record, dict):
        raise ValueError("record は項目名と値の辞書で指定してください")
    names = _check_required(required)
    # 必須項目のうち、無い・空の値のものを要求の順序で集める
    missing = [n for n in names if n not in record or _is_empty(record[n])]
    # 必須項目に無い項目を、記録にあった順序で集める
    unknown = [k for k in record if k not in names]
    ok = not missing and not unknown
    display = _make_display(missing, unknown, ok)
    return {"missing": missing, "unknown": unknown, "ok": ok, "display": display}


# {"責務":{"_make_display":"検査結果から日本語の1行の表示文を作る"},
#  "処理":["問題が無ければ「問題なし」と返す","欠けた項目と未知の項目を分けて並べる"],
#  "引数":{"missing":"欠けた必須項目の一覧","unknown":"未知の項目の一覧","ok":"問題が無いか"},
#  "戻り値":"日本語の1行",
#  "エラー":{}}
def _make_display(missing, unknown, ok):
    # 問題が無い時は、その旨だけを返す
    if ok:
        return "記録の項目は問題なしです"
    parts = []
    if missing:
        parts.append("欠けた必須項目: " + "、".join(missing))
    if unknown:
        parts.append("未知の項目: " + "、".join(unknown))
    return "；".join(parts)


# {"責務":{"_date_identity":"日付の値を重複を見る鍵にする"},
#  "処理":["文字列は前後の空白を除いて使う","その他の値は型も含めた表現にする（1 と \"1\" を区別する）"],
#  "引数":{"value":"日付の値"},
#  "戻り値":"比較に使える鍵（文字列）",
#  "エラー":{}}
def _date_identity(value):
    # 文字列は前後の空白の違いで別の日付にならないよう、整える
    if isinstance(value, str):
        return "s:" + value.strip()
    # 文字列以外は型と値の表現を鍵にし、1 と "1" を取り違えないようにする
    return "o:" + type(value).__name__ + ":" + repr(value)


# {"責務":{"check_records":"記録の列を1件ずつ検査し、同じ日付の記録が二つ以上あるものを集める"},
#  "処理":["records を一覧にし、各件を check_record で検査する","日付の値が空の件は重複の判定から外す","同じ日付の記録の位置を集め、二件以上のものを duplicates にする"],
#  "引数":{"records":"記録（辞書）の列","required":"必須項目名の一覧（空不可）","date_key":"日付の項目名（既定 \"日付\"）"},
#  "戻り値":"{\"results\": 各件の check_record の結果の一覧, \"duplicates\": [{\"date\": 日付の値, \"indices\": 位置の一覧}], \"ok\": 全件が問題なく重複も無いか}",
#  "エラー":{"ValueError":"required が空・不正、各件が辞書でない、または date_key が不正な場合"}}
def check_records(records, required, date_key="日付"):
    # 日付の項目名は空でない文字列でなければ、重複を見られない
    if not isinstance(date_key, str) or date_key.strip() == "":
        raise ValueError("date_key は空でない文字列で指定してください")
    names = _check_required(required)
    results = []
    # 日付の鍵ごとに、その鍵を持つ記録の位置と日付の値を集める
    groups = {}
    for index, record in enumerate(records):
        results.append(check_record(record, names))
        # 日付が無い・空の記録は重複の判定から外す
        if date_key not in record or _is_empty(record[date_key]):
            continue
        key = _date_identity(record[date_key])
        if key not in groups:
            groups[key] = {"date": record[date_key], "indices": []}
        groups[key]["indices"].append(index)
    # 位置が二つ以上ある日付だけを重複として返す（出現順を保つ）
    duplicates = [g for g in groups.values() if len(g["indices"]) >= 2]
    ok = not duplicates and all(r["ok"] for r in results)
    return {"results": results, "duplicates": duplicates, "ok": ok}
