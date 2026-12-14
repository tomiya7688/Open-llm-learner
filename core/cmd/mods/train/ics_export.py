# 予定の時刻の知らせ（リマインダー）を ICS（RFC 5545 の最小限）の文字列にする（U2104）。標準ライブラリだけを使い、外部へは送らない。
# {"責務":{"モジュール":"U2101 の予定（at と text）を VCALENDAR の文字列にする"},
#  "処理":["予定の形と時刻を検査する","予定ごとに UID・DTSTART・SUMMARY を持つ VEVENT を作る","文字の逃がしと 75 オクテットの折り返しをして CRLF で連結する"],
#  "引数":{},"戻り値":{},"副作用":{},
#  "エラー":{"ValueError":"時刻の形式違い、文言が空、予定の形が違う、now の型違い"}}
import datetime
import hashlib
import re

PRODID = "-//Open-llm-learner//reminder-ics//JA"
LINE_LIMIT = 75
TIME_FORMAT = "%Y-%m-%dT%H:%M:%S"
_AT_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}")


# {"責務":{"_parse_at":"ISO 8601（秒まで）の文字列を、タイムゾーンなしの datetime にする"},
#  "処理":["形式（YYYY-MM-DDTHH:MM:SS）を正規表現で確かめる","strptime で解析し、存在しない日時を弾く"],
#  "引数":{"at":"時刻の文字列"},
#  "戻り値":{"型":"datetime.datetime（タイムゾーンなし）"},
#  "副作用":{},
#  "エラー":{"ValueError":"文字列でない・形式違い・存在しない日時"}}
def _parse_at(at):
    if not isinstance(at, str) or not _AT_RE.fullmatch(at):
        raise ValueError("時刻は YYYY-MM-DDTHH:MM:SS の形式で指定してください")
    try:
        return datetime.datetime.strptime(at, TIME_FORMAT)
    except ValueError as e:
        raise ValueError("存在しない日時です") from e


# {"責務":{"_check_item":"予定の辞書から at と text を取り出し、検査して整える"},
#  "処理":["at と text の両方が有ることを確かめる","at を形式と存在する日時として検査する","text は文字列で、前後の空白を除いて空でないことを確かめる"],
#  "引数":{"raw":"予定の辞書（at と text を持つ）"},
#  "戻り値":{"型":"タプル (at, text)。at は YYYY-MM-DDTHH:MM:SS、text は前後の空白を除いた文字列"},
#  "副作用":{},
#  "エラー":{"ValueError":"辞書でない・キーが無い・時刻が不正・文言が空"}}
def _check_item(raw):
    if not isinstance(raw, dict) or "at" not in raw or "text" not in raw:
        raise ValueError("予定は at と text を持つ辞書で指定してください")
    when = _parse_at(raw["at"])
    text = raw["text"]
    if not isinstance(text, str) or not text.strip():
        raise ValueError("文言は空にできません")
    return when.strftime(TIME_FORMAT), text.strip()


# {"責務":{"_uid":"予定の at と text から、同じ入力で同じ UID を作る"},
#  "処理":["at と改行と text を連結して SHA-256 を取る","先頭 32 桁を使い、固定の接尾辞を付ける"],
#  "引数":{"at":"YYYY-MM-DDTHH:MM:SS の時刻","text":"検査済みの文言"},
#  "戻り値":{"型":"文字列（UID）"},
#  "副作用":{},
#  "エラー":{}}
def _uid(at, text):
    digest = hashlib.sha256(f"{at}\n{text}".encode("utf-8")).hexdigest()[:32]
    return f"{digest}@open-llm-learner"


# {"責務":{"_dtstamp":"now を UTC の DTSTAMP 形式（YYYYMMDDTHHMMSSZ）にする"},
#  "処理":["タイムゾーン付きは UTC に変換する","タイムゾーンなしは UTC の時刻として扱う","ICS の形式で文字列にする"],
#  "引数":{"now":"datetime（タイムゾーンの有無は問わない）"},
#  "戻り値":{"型":"文字列（YYYYMMDDTHHMMSSZ）"},
#  "副作用":{},
#  "エラー":{"ValueError":"datetime でない"}}
def _dtstamp(now):
    if not isinstance(now, datetime.datetime):
        raise ValueError("今の時刻は datetime で指定してください")
    if now.tzinfo is not None:
        now = now.astimezone(datetime.timezone.utc).replace(tzinfo=None)
    return now.strftime("%Y%m%dT%H%M%SZ")


# {"責務":{"_escape":"文字列の値を RFC 5545 の規則で逃がす"},
#  "処理":["バックスラッシュを最初に \\\\ にする（後で付ける \\ と混ざらないように）","改行（CRLF・CR・LF）を \\n にする","カンマ・セミコロンの前に \\ を付ける"],
#  "引数":{"text":"逃がす前の文字列"},
#  "戻り値":{"型":"文字列（逃がした後）"},
#  "副作用":{},
#  "エラー":{}}
def _escape(text):
    # バックスラッシュを最初に逃がす。後から付ける \ を二重にしないため
    text = text.replace("\\", "\\\\")
    # 改行を一つの形（\n）にそろえる。CRLF を CR や LF より先に扱う
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\\n")
    return text.replace(",", "\\,").replace(";", "\\;")


# {"責務":{"_fold":"1 行を 75 オクテット以下に折り返す（文字の途中では割らない）"},
#  "処理":["文字ごとの UTF-8 のオクテット数を足し、上限を超える前に折る","2 行目以降は先頭の空白 1 つを含めて 75 オクテット以内にする"],
#  "引数":{"line":"折り返す前の 1 行（改行を含まない）"},
#  "戻り値":{"型":"文字列（継続行は CRLF と空白で始まる）"},
#  "副作用":{},
#  "エラー":{}}
def _fold(line):
    pieces = []
    current = ""
    size = 0
    limit = LINE_LIMIT
    for ch in line:
        n = len(ch.encode("utf-8"))
        # 上限を超えるなら、ここまでを一行にして次の行を始める
        if size + n > limit:
            pieces.append(current)
            current = ""
            size = 0
            # 継続行は先頭の空白が 1 オクテットを使うので、内容は 74 オクテットまで
            limit = LINE_LIMIT - 1
        current += ch
        size += n
    pieces.append(current)
    return "\r\n ".join(pieces)


# {"責務":{"_vevent":"1 件の予定を VEVENT の行の一覧にする"},
#  "処理":["UID・DTSTAMP・DTSTART（at の時刻、タイムゾーンなし）・SUMMARY を並べる","SUMMARY の文言は _escape で逃がす"],
#  "引数":{"at":"YYYY-MM-DDTHH:MM:SS の時刻","text":"検査済みの文言","stamp":"DTSTAMP の文字列"},
#  "戻り値":{"型":"文字列の一覧（折り返す前の行）"},
#  "副作用":{},
#  "エラー":{}}
def _vevent(at, text, stamp):
    start = datetime.datetime.strptime(at, TIME_FORMAT).strftime("%Y%m%dT%H%M%S")
    return [
        "BEGIN:VEVENT",
        f"UID:{_uid(at, text)}",
        f"DTSTAMP:{stamp}",
        f"DTSTART:{start}",
        f"SUMMARY:{_escape(text)}",
        "END:VEVENT",
    ]


# {"責務":{"to_ics":"予定の一覧を VCALENDAR の文字列（CRLF 区切り）にする"},
#  "処理":["now の型を確かめ、DTSTAMP の文字列を作る","各予定を検査し、UID が同じものは一件にまとめる","時刻の順（同時刻は文言の順）に VEVENT を並べ、VCALENDAR で囲む"],
#  "引数":{"items":"予定の一覧（各要素は at と text を持つ辞書。U2101 の list_all の戻り値を渡せる）","now":"DTSTAMP に使う今の時刻（datetime）"},
#  "戻り値":{"型":"文字列（VCALENDAR。末尾は CRLF）。予定が空なら VEVENT の無い VCALENDAR"},
#  "副作用":{},
#  "エラー":{"ValueError":"items が一覧でない、予定の形・時刻・文言が不正、now が datetime でない"}}
def to_ics(items, now):
    if not isinstance(items, (list, tuple)):
        raise ValueError("予定は一覧で指定してください")
    stamp = _dtstamp(now)
    # UID をキーにして、同じ予定を一件にまとめる
    events = {}
    for raw in items:
        at, text = _check_item(raw)
        events.setdefault(_uid(at, text), (at, text))
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{PRODID}", "CALSCALE:GREGORIAN"]
    for at, text in sorted(events.values()):
        lines.extend(_vevent(at, text, stamp))
    lines.append("END:VCALENDAR")
    return "".join(_fold(line) + "\r\n" for line in lines)
