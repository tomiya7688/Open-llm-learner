# 観測の記録と未観測の一覧（U3612）。日付・対象名・天候の行から対象ごとの回数と最後の日を求め、確かめたい対象のうち未観測のものを一覧にする純粋な関数。
# 決めた点: 日付は YYYY-MM-DD の文字列だけを受け付け、暦に無い日付（2 月 30 日など）も拒否する。天候は行の形を確かめるために受け取るが、集計には使わない。確かめたい対象は重複を除き、与えた順を保つ。
# ファイルや外部には触れず、標準ライブラリだけを使う。
import datetime
import re


# 日付の形（YYYY-MM-DD の数字 4・2・2 桁）。末尾の改行なども含めて全体が一致する時だけ受け付ける
_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


# {"責務":"日付を検査し、ISO 形式（YYYY-MM-DD）の文字列として返す",
#  "処理":["str 以外を ValueError で拒否する","形が YYYY-MM-DD と全体で一致することを確かめる","暦に存在する日付であることを datetime で確かめる"],
#  "引数":{"s":"検査する日付の文字列"},
#  "戻り値":{"str":"検査した日付（YYYY-MM-DD）"},
#  "エラー":{"ValueError":"str でない、形が合わない、または暦に無い日付の場合"}}
def _iso_date(s):
    if not isinstance(s, str) or not _DATE_RE.fullmatch(s):
        raise ValueError(f"日付は YYYY-MM-DD の形で指定してください: {s!r}")
    try:
        datetime.date.fromisoformat(s)
    except ValueError:
        raise ValueError(f"暦に無い日付です: {s!r}")
    return s


# {"責務":"対象名を検査し、空でない文字列として返す",
#  "処理":["str 以外を ValueError で拒否する","空白だけの名前を ValueError で拒否する"],
#  "引数":{"name":"検査する対象名"},
#  "戻り値":{"str":"検査した対象名（前後の空白は除かない）"},
#  "エラー":{"ValueError":"str でない、または空の場合"}}
def _target(name):
    if not isinstance(name, str) or name.strip() == "":
        raise ValueError(f"対象名は空でない文字列で指定してください: {name!r}")
    return name


# {"責務":"観測の行を検査し、日付・対象名・天候の三つの値を取り出す",
#  "処理":["行が list か tuple で、列が 3 つであることを確かめる","日付・対象名・天候をそれぞれ検査する（天候は str であればよい）"],
#  "引数":{"row":"観測の行（日付・対象名・天候の列）"},
#  "戻り値":{"tuple":"（日付, 対象名）の組"},
#  "エラー":{"ValueError":"行の形が合わない、または値の検査に失敗した場合"}}
def _row(row):
    if not isinstance(row, (list, tuple)) or len(row) != 3:
        raise ValueError("観測の行は、日付・対象名・天候の 3 つの列で指定してください")
    date, target, weather = row
    if not isinstance(weather, str):
        raise ValueError(f"天候は文字列で指定してください: {weather!r}")
    return _iso_date(date), _target(target)


# {"責務":"観測の行から対象ごとの回数と最後の日を求め、確かめたい対象のうち未観測のものを一覧にする",
#  "処理":["rows が list か tuple であることを確かめる","各行を検査し、対象ごとに回数を数え、最後の日（ISO 形式は文字列の大小が日付の前後と一致する）を残す","確かめたい対象を検査して重複を除き、与えた順で観測の無いものを集める"],
#  "引数":{"rows":"観測の行の列（各行は日付・対象名・天候の 3 つ）","targets":"確かめたい対象名の列"},
#  "戻り値":{"dict":{"counts":"対象名をキーに、{count: 回数, last: 最後の日（YYYY-MM-DD）} を入れた辞書（初めて現れた順）","unobserved":"確かめたい対象のうち観測の無い対象名の列（与えた順）"}},
#  "エラー":{"ValueError":"rows・targets が列でない、行の形・日付・対象名・天候が不正、確かめたい対象が不正な場合"}}
def observation_summary(rows, targets):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("観測の行は list か tuple の列で指定してください")
    if not isinstance(targets, (list, tuple)):
        raise ValueError("確かめたい対象は list か tuple の列で指定してください")

    counts = {}
    for row in rows:
        date, target = _row(row)
        if target not in counts:
            counts[target] = {"count": 0, "last": date}
        entry = counts[target]
        entry["count"] += 1
        # ISO 形式なので、文字列の大小がそのまま日付の前後になる
        if date > entry["last"]:
            entry["last"] = date

    # 確かめたい対象は、検査して重複を除き、与えた順を保つ
    unobserved = []
    seen = set()
    for t in targets:
        t = _target(t)
        if t in seen:
            continue
        seen.add(t)
        if t not in counts:
            unobserved.append(t)

    return {"counts": counts, "unobserved": unobserved}
