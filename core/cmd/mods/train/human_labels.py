# 人の修正ラベルの保持と生成元 metadata（U524）。
# {"責務":{"module":"モデルが付けたラベルを人が直した記録（original・corrected・source・reviewer）と、生成元 metadata を保持し、JSON へ保存・読み込み検査する"},
#  "処理":["修正を 1 件の dict にする（同じ値なら changed=False）","生成元 metadata（UTC 時刻・入力 digest・ツール版）を作る","一覧を原子的に保存する","読み込んで必須項目と型を検査する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"write_labels だけが書く。外部の通信はしない"}}
import datetime
import json
import os

from atomic_io import atomic_write_json

LABELS_VERSION = 1
TOOL_VERSION = "human_labels/1"


# {"責務":{"_check_text":"値が文字列かを確かめる"},
#  "引数":{"name":"項目名","value":"検査する値","allow_empty":"空文字列を許すか"},"戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"文字列でない、または空が許されないのに空の場合"}}
def _check_text(name, value, allow_empty=True):
    if not isinstance(value, str):
        raise ValueError("%s は文字列にしてください" % name)
    if not allow_empty and not value.strip():
        raise ValueError("%s が空です" % name)


# {"責務":{"_check_source":"source の形を検査する（絶対パスは拒否）"},
#  "引数":{"source":"{\"name\": ファイル名, \"row\": 行番号(1 以上)} の dict"},"戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"形が不正、name が空・絶対パス・パス区切りを含む、row が 1 以上の整数でない場合"}}
def _check_source(source):
    if not isinstance(source, dict):
        raise ValueError("source は dict にしてください")
    name, row = source.get("name"), source.get("row")
    _check_text("source.name", name, allow_empty=False)
    if os.path.isabs(name) or "/" in name or "\\" in name:
        raise ValueError("source.name はファイル名だけにしてください（絶対パスは記録しません）")
    if isinstance(row, bool) or not isinstance(row, int) or row < 1:
        raise ValueError("source.row は 1 以上の整数にしてください")


# {"責務":{"record_correction":"人による修正を 1 件のラベル記録にする"},
#  "処理":["original・corrected・reviewer を文字列として検査する","source を検査する","original と corrected を比べて changed を決める"],
#  "引数":{"original":"元のラベル","corrected":"人が直したラベル","source":"{name, row}（name はファイル名のみ）","reviewer":"利用者が付けた識別子（氏名などの個人情報は入れない）"},
#  "戻り値":{"型":"dict（original・corrected・source・reviewer・changed）"},
#  "エラー":{"ValueError":"項目の型や内容が不正な場合"},
#  "補足":"changed が False の記録は write_labels に渡しても保存されず、呼び出し側で捨てる"}
def record_correction(original, corrected, source, reviewer):
    _check_text("original", original)
    _check_text("corrected", corrected, allow_empty=False)
    _check_text("reviewer", reviewer, allow_empty=False)
    _check_source(source)
    return {
        "original": original,
        "corrected": corrected,
        "source": {"name": source["name"], "row": source["row"]},
        "reviewer": reviewer,
        "changed": original != corrected,
    }


# {"責務":{"build_metadata":"生成元 metadata を作る"},
#  "引数":{"input_digest":"生成に使った入力の digest（dataset_manifest の digest など）","now":"生成時刻（UTC の datetime、省略時は現在）"},
#  "戻り値":{"型":"dict（generated_at・input_digest・tool_version）"},
#  "エラー":{"ValueError":"input_digest が空文字列か文字列でない、now が UTC でない場合"}}
def build_metadata(input_digest, now=None):
    _check_text("input_digest", input_digest, allow_empty=False)
    if now is None:
        now = datetime.datetime.now(datetime.timezone.utc)
    if now.tzinfo is None or now.utcoffset() != datetime.timedelta(0):
        raise ValueError("now は UTC の時刻にしてください")
    return {
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "input_digest": input_digest,
        "tool_version": TOOL_VERSION,
    }


# {"責務":{"write_labels":"変更のあったラベルと生成元 metadata を JSON に保存する"},
#  "処理":["各記録を検査し直す","changed が False の記録を除く","原子的に書く"],
#  "引数":{"path":"保存先","labels":"record_correction の戻り値の列","metadata":"build_metadata の戻り値"},
#  "戻り値":{"型":"保存した件数"},
#  "副作用":{"ファイル":"path を原子的に置き換える"},
#  "エラー":{"ValueError":"記録や metadata の形が不正な場合"}}
def write_labels(path, labels, metadata):
    _check_metadata(metadata)
    kept = []
    for item in labels:
        rec = record_correction(item.get("original"), item.get("corrected"), item.get("source"), item.get("reviewer")) \
            if isinstance(item, dict) else _bad_item()
        if rec["changed"]:
            kept.append(rec)
    doc = {"version": LABELS_VERSION, "metadata": metadata, "labels": kept}
    atomic_write_json(path, doc, indent=2, sort_keys=True, ensure_ascii=False)
    return len(kept)


# {"責務":{"_bad_item":"ラベル記録が dict でない時の誤りを送出する"},
#  "エラー":{"ValueError":"常に送出する"}}
def _bad_item():
    raise ValueError("ラベルの記録は dict にしてください")


# {"責務":{"_check_metadata":"生成元 metadata の必須項目と型を検査する"},
#  "引数":{"metadata":"dict"},"戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"項目の欠け・型の違い・時刻の形の不正"}}
def _check_metadata(metadata):
    if not isinstance(metadata, dict):
        raise ValueError("metadata は dict にしてください")
    for key in ("generated_at", "input_digest", "tool_version"):
        _check_text("metadata." + key, metadata.get(key), allow_empty=False)
    try:
        datetime.datetime.strptime(metadata["generated_at"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise ValueError("metadata.generated_at は UTC の ISO 形式（末尾 Z）にしてください")


# {"責務":{"read_labels":"保存したラベルの JSON を読み込んで検査する"},
#  "処理":["JSON として読む","version・metadata・labels を検査する","各ラベルの必須項目と型を検査する"],
#  "引数":{"path":"読み込むファイル"},"戻り値":{"型":"dict（version・metadata・labels）"},
#  "エラー":{"ValueError":"JSON でない、必須項目が無い、型が違う、changed が実際の差と合わない場合"}}
def read_labels(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            doc = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError("JSON として読めません: %s" % e)
    if not isinstance(doc, dict) or doc.get("version") != LABELS_VERSION:
        raise ValueError("version が不正です")
    _check_metadata(doc.get("metadata"))
    labels = doc.get("labels")
    if not isinstance(labels, list):
        raise ValueError("labels は配列にしてください")
    for item in labels:
        if not isinstance(item, dict):
            _bad_item()
        rec = record_correction(item.get("original"), item.get("corrected"), item.get("source"), item.get("reviewer"))
        if item.get("changed") is not rec["changed"]:
            raise ValueError("changed が original と corrected の差と合いません")
    return doc
