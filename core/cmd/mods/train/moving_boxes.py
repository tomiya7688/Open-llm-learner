# 引っ越しの段ボール一覧（箱番号・部屋・中身）を、箱順と部屋順の二通りに並べる純粋な関数。
# ファイルやネットワークには触れず、不正な入力は ValueError で止める。
# 箱番号と部屋名は文字列として比べる（例: "B10" は "B2" より前）。

# 行が持つ項目の名前
_FIELDS = ("box", "room", "contents")


# {"責務":"行の一覧が必要な項目を持ち、空でなく、箱番号が重複しないことを確かめる",
#  "処理":["各行が dict で box・room・contents を持つことを確かめる","各項目が空でない文字列であることを確かめる（前後の空白だけも空とみなす）","箱番号が重複していないことを確かめる","項目だけを残した dict の list を作る"],
#  "引数":{"rows":"段ボールの行の list（box・room・contents を持つ dict）"},
#  "戻り値":{"list[dict]":"項目だけを持つ行の list（入力の順）"},
#  "エラー":{"ValueError":"行・項目が不正、空の文字列、または箱番号が重複する場合"},
#  "副作用":{}}
def _check_rows(rows):
    if not isinstance(rows, list):
        raise ValueError("行は list で指定してください")
    seen = set()
    checked = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("各行は dict で指定してください")
        for field in _FIELDS:
            if field not in row:
                raise ValueError(f"{field} がありません")
            value = row[field]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} は空でない文字列で指定してください")
        if row["box"] in seen:
            raise ValueError(f"箱番号が重複しています: {row['box']}")
        seen.add(row["box"])
        checked.append({field: row[field] for field in _FIELDS})
    return checked


# {"責務":"段ボールの一覧を箱順と部屋順に並べ直す",
#  "処理":["行を検査する","箱番号の文字列順に並べて by_box を作る","部屋ごとに箱番号を集め、部屋名の順に並べて by_room を作る"],
#  "引数":{"rows":"段ボールの行の list（box・room・contents を持つ dict、box は重複不可）"},
#  "戻り値":{"dict":"{\"by_box\": 箱番号順の行の list, \"by_room\": {部屋名: [箱番号, ...]}}（部屋名は順序付き、箱番号は昇順）"},
#  "エラー":{"ValueError":"行・項目が不正、空の文字列、または箱番号が重複する場合"},
#  "副作用":{}}
def box_listing(rows):
    checked = _check_rows(rows)
    by_box = sorted(checked, key=lambda row: row["box"])
    boxes_by_room = {}
    for row in by_box:
        boxes_by_room.setdefault(row["room"], []).append(row["box"])
    by_room = {room: boxes_by_room[room] for room in sorted(boxes_by_room)}
    return {"by_box": by_box, "by_room": by_room}
