# 予定の時刻の知らせ（リマインダー）の登録と判定（U2101）。外部の通知は使わず、呼び出し側が渡す JSON パスだけに保存する。
# {"責務":{"モジュール":"利用者の予定（日時と文言）を JSON に保存し、時刻を過ぎた未通知の項目を返す"},
#  "処理":["add で日時と文言を検査して追加する","due で at が now 以前かつ未通知の項目を時刻順に返し、通知済みの印を保存する","list_all で全件を時刻順に返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"呼び出し側のパスへ原子的に保存する（due は通知済みの印を書き込む）"},
#  "エラー":{"ValueError":"時刻・文言の不正、保存ファイルの破損"}}
import datetime
import json
import os
import re

from atomic_io import atomic_write_json

MAX_TEXT_LEN = 200
TIME_FORMAT = "%Y-%m-%dT%H:%M:%S"
_AT_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}")


# {"責務":{"_parse_at":"ISO 8601（秒まで）の文字列を、タイムゾーンなしの datetime にする"},
#  "処理":["形式（YYYY-MM-DDTHH:MM:SS）を正規表現で確かめる","strptime で解析し、存在しない日時を弾く"],
#  "引数":{"at":"時刻の文字列"},
#  "戻り値":{"型":"datetime.datetime（タイムゾーンなし）"},
#  "エラー":{"ValueError":"文字列でない・形式違い・存在しない日時"}}
def _parse_at(at):
    if not isinstance(at, str) or not _AT_RE.fullmatch(at):
        raise ValueError("時刻は YYYY-MM-DDTHH:MM:SS の形式で指定してください")
    try:
        return datetime.datetime.strptime(at, TIME_FORMAT)
    except ValueError as e:
        raise ValueError("存在しない日時です") from e


# {"責務":{"_coerce_now":"due に渡された今の時刻を、タイムゾーンなしの datetime にそろえる"},
#  "処理":["datetime ならタイムゾーンの有無を確かめる","文字列なら _parse_at で解析する"],
#  "引数":{"now":"datetime、または YYYY-MM-DDTHH:MM:SS の文字列"},
#  "戻り値":{"型":"datetime.datetime（タイムゾーンなし）"},
#  "エラー":{"ValueError":"タイムゾーン付き・型違い・形式違い"}}
def _coerce_now(now):
    if isinstance(now, str):
        return _parse_at(now)
    if not isinstance(now, datetime.datetime):
        raise ValueError("今の時刻は datetime か文字列で指定してください")
    if now.tzinfo is not None:
        raise ValueError("今の時刻はタイムゾーンなしで指定してください")
    return now


# {"責務":{"_check_data":"読み込んだ保存内容が想定の形かを確かめ、壊れていれば ValueError にする"},
#  "処理":["トップレベルが辞書で items が一覧かを確かめる","各項目の id・at・text・notified の型と形式を確かめる"],
#  "引数":{"data":"json.load の結果"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"形式が想定と違う"}}
def _check_data(data):
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("保存ファイルの形式が壊れています")
    for item in data["items"]:
        if not isinstance(item, dict):
            raise ValueError("保存ファイルの項目が壊れています")
        ok = (
            isinstance(item.get("id"), int)
            and not isinstance(item.get("id"), bool)
            and isinstance(item.get("text"), str)
            and isinstance(item.get("notified"), bool)
        )
        if not ok:
            raise ValueError("保存ファイルの項目が壊れています")
        _parse_at(item.get("at"))


# {"責務":{"_load":"保存ファイルを読み、内容を検査して返す。ファイルが無ければ空の内容を返す"},
#  "処理":["ファイルが無ければ空の内容を返す","JSON として読み、壊れていれば ValueError にする","_check_data で形を確かめる"],
#  "引数":{"path":"保存ファイルのパス"},
#  "戻り値":{"型":"辞書 {version, items}"},
#  "副作用":{},
#  "エラー":{"ValueError":"JSON が壊れている・形式が想定と違う"}}
def _load(path):
    if not os.path.exists(path):
        return {"version": 1, "items": []}
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError("保存ファイルが壊れています（JSON として読めません）") from e
    _check_data(data)
    return data


# {"責務":{"_save":"内容を JSON として原子的に保存する"},
#  "処理":["atomic_write_json で UTF-8 の JSON として書く"],
#  "引数":{"path":"保存先のパス","data":"保存する辞書"},
#  "戻り値":{"型":"なし"},
#  "副作用":{"ファイル":"path を原子的に置き換える"}}
def _save(path, data):
    atomic_write_json(path, data, ensure_ascii=False, indent=2)


# {"責務":{"add":"日時と文言を検査し、リマインダーを保存ファイルへ追加する"},
#  "処理":["at を形式と存在する日時として検査する（過去の時刻も受け付ける）","文言の前後の空白を除き、空でなく 200 文字以内かを確かめる","保存内容を読み、重複しない id を付けて追加し、保存する"],
#  "引数":{"path":"保存ファイルのパス（呼び出し側が指定する）","at":"ISO 8601 の日時（YYYY-MM-DDTHH:MM:SS）","text":"知らせる文言"},
#  "戻り値":{"型":"辞書 {id, at, text}"},
#  "副作用":{"ファイル":"path を原子的に置き換える（入力が不正なら書かない）"},
#  "エラー":{"ValueError":"時刻の形式違い、空または長すぎる文言、保存ファイルの破損"}}
def add(path, at, text):
    when = _parse_at(at)
    if not isinstance(text, str) or not text.strip():
        raise ValueError("文言は空にできません")
    text = text.strip()
    if len(text) > MAX_TEXT_LEN:
        raise ValueError("文言は 200 文字以内にしてください")
    data = _load(path)
    next_id = max((item["id"] for item in data["items"]), default=0) + 1
    entry = {"id": next_id, "at": when.strftime(TIME_FORMAT), "text": text, "notified": False}
    data["items"].append(entry)
    _save(path, data)
    return {"id": entry["id"], "at": entry["at"], "text": entry["text"]}


# {"責務":{"due":"今の時刻を過ぎた未通知の知らせを時刻順に返し、通知済みの印を付けて保存する"},
#  "処理":["now をタイムゾーンなしの datetime にそろえる","at <= now かつ未通知の項目を時刻順（同時刻は id 順）に集める","集めた項目を通知済みにして保存する（該当が無ければ書かない）"],
#  "引数":{"path":"保存ファイルのパス","now":"今の時刻（datetime、または YYYY-MM-DDTHH:MM:SS の文字列）"},
#  "戻り値":{"型":"一覧（各要素は辞書 {id, at, text}）"},
#  "副作用":{"ファイル":"該当があれば通知済みの印を書いて path を原子的に置き換える"},
#  "エラー":{"ValueError":"now の形式・タイムゾーン違い、保存ファイルの破損"}}
def due(path, now):
    current = _coerce_now(now)
    data = _load(path)
    hits = [
        item for item in data["items"]
        if not item["notified"] and _parse_at(item["at"]) <= current
    ]
    hits.sort(key=lambda item: (item["at"], item["id"]))
    if not hits:
        return []
    for item in hits:
        item["notified"] = True
    _save(path, data)
    return [{"id": item["id"], "at": item["at"], "text": item["text"]} for item in hits]


# {"責務":{"list_all":"保存されている全件を時刻順（同時刻は id 順）に返す。通知済みも含む"},
#  "処理":["保存内容を読む（ファイルが無ければ空）","at と id の順に並べて返す"],
#  "引数":{"path":"保存ファイルのパス"},
#  "戻り値":{"型":"一覧（各要素は辞書 {id, at, text, notified}）"},
#  "副作用":{},
#  "エラー":{"ValueError":"保存ファイルの破損"}}
def list_all(path):
    data = _load(path)
    items = sorted(data["items"], key=lambda item: (item["at"], item["id"]))
    return [
        {"id": item["id"], "at": item["at"], "text": item["text"], "notified": item["notified"]}
        for item in items
    ]
