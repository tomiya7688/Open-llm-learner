# 修理の記録と期限の一覧（U3609）。日付・対象・修理内容・費用・保証期限（省略可）の行から、対象ごとの回数と費用の合計、基準日から見た保証の期限切れ・期限間近（30 日以内）を出す純粋な関数。
# 決めた点: 基準日 as_of は引数で受け、今日の日付は取らない。保証期限が基準日と同じ日は期限切れにせず、期限間近（0 日後）として扱う。費用は有限な数なら符号を問わず合計する。
# ファイルや外部には触れず、標準ライブラリだけを使う。不正な入力は ValueError で止める。
import datetime
import math


# {"責務":"数の一つを検査し、float にして返す（bool と文字列は拒否し、NaN・無限大も拒否する）",
#  "処理":["bool と int・float 以外を ValueError で拒否する","float に変換し、範囲外の大きさ（OverflowError）も ValueError にする","有限でない値を ValueError で拒否する"],
#  "引数":{"x":"検査する数","name":"エラー文に使う項目名"},
#  "戻り値":{"float":"検査して変換した数"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"数が int・float 以外、bool、または有限でない場合"}}
def _number(x, name):
    # bool は int の一種だが、数として扱わない
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    try:
        v = float(x)
    except OverflowError:
        raise ValueError(f"{name} が大きすぎます")
    if not math.isfinite(v):
        raise ValueError(f"{name} は有限な値で指定してください")
    return v


# {"責務":"日付を一つ検査し、datetime.date にして返す（date はそのまま、文字列は ISO の日付として読む）",
#  "処理":["datetime の実体は日付として扱わず拒否する","date の実体ならそのまま返す","文字列なら date.fromisoformat で読み、読めなければ ValueError にする"],
#  "引数":{"d":"検査する日付（date か ISO の日付文字列）","name":"エラー文に使う項目名"},
#  "戻り値":{"date":"検査して変換した日付"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"日付として読めない場合"}}
def _date(d, name):
    if isinstance(d, datetime.datetime):
        raise ValueError(f"{name} は date か ISO の日付文字列で指定してください")
    if isinstance(d, datetime.date):
        return d
    if isinstance(d, str):
        try:
            return datetime.date.fromisoformat(d)
        except ValueError:
            pass
    raise ValueError(f"{name} {d!r} は ISO の日付（YYYY-MM-DD）で指定してください")


# {"責務":"空でない文字列を検査する",
#  "処理":["str であることを確かめる","空文字（空白だけを含む場合も）を拒否する"],
#  "引数":{"s":"検査する文字列","name":"エラー文に使う項目名"},
#  "戻り値":{"str":"検査した文字列（そのまま返す）"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"str でない、または空の場合"}}
def _text(s, name):
    if not isinstance(s, str) or s.strip() == "":
        raise ValueError(f"{name} は空でない文字列で指定してください")
    return s


# {"責務":"一つの行を検査し、日付・対象・修理内容・費用・保証期限（省略可）を取り出す",
#  "処理":["行が dict であることを確かめる","date・target・content・cost を取り出して検査する","warranty_until が None でなければ日付として検査する"],
#  "引数":{"row":"日付・対象・修理内容・費用・保証期限（warranty_until、省略可または None）を持つ dict","i":"行の番号（エラー文に使う）"},
#  "戻り値":{"tuple":"(日付, 対象, 修理内容, 費用, 保証期限の date または None)"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"行が dict でない、必要な項目が無い、値が不正な場合"}}
def _row(row, i):
    if not isinstance(row, dict):
        raise ValueError(f"行 {i} は dict で指定してください")
    for key in ("date", "target", "content", "cost"):
        if key not in row:
            raise ValueError(f"行 {i} に {key} がありません")
    day = _date(row["date"], f"行 {i} の日付")
    target = _text(row["target"], f"行 {i} の対象")
    content = _text(row["content"], f"行 {i} の修理内容")
    cost = _number(row["cost"], f"行 {i} の費用")
    warranty = row.get("warranty_until")
    if warranty is not None:
        warranty = _date(warranty, f"行 {i} の保証期限")
    return day, target, content, cost, warranty


# {"責務":"修理の行の列から、対象ごとの回数と費用の合計、基準日から見た保証の期限切れ・期限間近の一覧を出す",
#  "処理":["rows が list か tuple であることを確かめ、各行を検査する","基準日 as_of を date（または ISO の日付文字列）として検査する","対象ごとに回数と費用を合計する","保証期限のある行を、基準日からの残り日数で期限切れ（残り日数が負）と期限間近（0〜30 日）に分ける","各一覧は期限の早い順、同じ期限なら対象名の順に並べる"],
#  "引数":{"rows":"行の list か tuple。各行は date（ISO 文字列か date）・target（対象名）・content（修理内容）・cost（費用、有限な数）・warranty_until（保証期限、省略可または None）を持つ dict","as_of":"基準日（date か ISO の日付文字列）。今日の日付は使わない"},
#  "戻り値":{"dict":"by_target（対象名をキーに count と cost を持つ dict）と warranty（expired・expiring_soon の list。各要素は target・warranty_until（ISO 文字列）・days_left（基準日からの残り日数）を持つ dict）"},
#  "副作用":"なし（引数を書き換えない）",
#  "エラー":{"ValueError":"rows が list・tuple でない、行が不正、基準日が不正な場合"},
#  "補足":"期限間近は残り日数が 0 以上 30 以下の行。基準日と同じ日の期限は期限切れに入れない"}
def summarize_repairs(rows, as_of):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("rows は list か tuple で指定してください")
    base = _date(as_of, "基準日")
    parsed = [_row(r, i) for i, r in enumerate(rows)]

    by_target = {}
    expired = []
    expiring_soon = []
    for _day, target, _content, cost, warranty in parsed:
        tot = by_target.setdefault(target, {"count": 0, "cost": 0.0})
        tot["count"] += 1
        tot["cost"] += cost

        if warranty is None:
            continue
        # 残り日数は保証期限から基準日を引いた日数（負なら期限切れ）
        days_left = (warranty - base).days
        item = {
            "target": target,
            "warranty_until": warranty.isoformat(),
            "days_left": days_left,
        }
        if days_left < 0:
            expired.append(item)
        elif days_left <= 30:
            expiring_soon.append(item)

    # 期限の早い順。同じ期限なら対象名の順
    def _order(item):
        return (item["warranty_until"], item["target"])

    expired.sort(key=_order)
    expiring_soon.sort(key=_order)
    return {
        "by_target": {k: by_target[k] for k in sorted(by_target)},
        "warranty": {"expired": expired, "expiring_soon": expiring_soon},
    }
