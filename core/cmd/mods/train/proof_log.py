# 校正の指摘の一覧（U3613）。行番号・指摘・対応の状態（「done」か「open」）の列を、行順の表と未対応の一覧にする純粋な関数。
# 決めた点: 同じ行番号の指摘は統合せず、入力の順を保ったまま行番号順に並べる。状態は大文字小文字を区別して完全一致で判定する。
# 標準ライブラリだけを使い、ファイルや外部には触れない。空の列は空の表と空の一覧を返す。

STATUSES = ("done", "open")


# {"責務":"一件の指摘の行を検査し、行番号・指摘・状態を持つ辞書にする",
#  "処理":["3 要素の list か tuple であることを確かめる","行番号が 1 以上の int（bool を除く）であることを確かめる","指摘が str であることを確かめる","状態が done・open のどちらかであることを確かめる"],
#  "引数":{"row":"（行番号, 指摘, 状態）の 3 要素の列","i":"行の番号（0 始まり、エラー文に使う）"},
#  "戻り値":{"dict":"line・note・status を持つ辞書"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"3 要素でない、行番号が 1 未満、状態が done・open 以外の場合","TypeError":"行番号が int でない（bool を含む）、または指摘が str でない場合"}}
def _entry(row, i):
    # 行の形を先に確かめる
    if not isinstance(row, (list, tuple)) or len(row) != 3:
        raise ValueError(f"行 {i} は（行番号, 指摘, 状態）の 3 要素で指定してください")
    line, note, status = row
    # bool は int の一種だが、行番号として扱わない
    if isinstance(line, bool) or not isinstance(line, int):
        raise TypeError(f"行 {i} の行番号は int で指定してください")
    if line < 1:
        raise ValueError(f"行 {i} の行番号は 1 以上で指定してください")
    if not isinstance(note, str):
        raise TypeError(f"行 {i} の指摘は str で指定してください")
    if status not in STATUSES:
        raise ValueError(f"行 {i} の状態は done か open で指定してください")
    return {"line": line, "note": note, "status": status}


# {"責務":"指摘の列を行番号順の表と、未対応（open）の一覧にする",
#  "処理":["rows が list か tuple であることを確かめる","各行を _entry で検査して辞書にする","行番号で安定ソートし（同じ行番号は入力の順を保つ）、表とする","表のうち状態が open のものを未対応の一覧とする"],
#  "引数":{"rows":"（行番号, 指摘, 状態）の 3 要素の列の list か tuple"},
#  "戻り値":{"dict":"table（行番号順の辞書の list）と open（未対応の辞書の list）を持つ辞書"},
#  "副作用":"なし（引数を書き換えない）",
#  "エラー":{"ValueError":"rows が list・tuple でない、行の形が不正、行番号が 1 未満、状態が不正な場合","TypeError":"行番号が int でない、または指摘が str でない場合"},
#  "補足":"空の rows は、空の table と空の open を返す"}
def proof_table(rows):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("rows は list か tuple で指定してください")
    entries = [_entry(r, i) for i, r in enumerate(rows)]
    # sorted は安定ソートなので、同じ行番号は入力の順を保つ
    table = sorted(entries, key=lambda e: e["line"])
    open_items = [e for e in table if e["status"] == "open"]
    return {"table": table, "open": open_items}
