# 利用者ごとの保存先の切り替え（U2102）。この機器の中だけで、利用者の名前と保存先のフォルダを対応づける。外部の認証や同期はしない。
# {"責務":{"モジュール":"利用者の名前（この機器の中だけの名前）と保存先のフォルダの対応を JSON に保存する"},
#  "処理":["add で名前と保存先を検査して登録する（同じ名前と存在しないフォルダは拒否）","list_all で登録の一覧を返す","root_of で名前の保存先を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"呼び出し側の保存ファイルへ原子的に保存する"},
#  "エラー":{"ValueError":"名前・保存先の不正、保存ファイルの破損","KeyError":"root_of で未登録の名前"}}
import json
import os
import re

from atomic_io import atomic_write_json

MAX_NAME_LEN = 20
# 英数字・ひらがな・カタカナ（長音記号を含む）・漢字・々 だけを名前に使える
_NAME_RE = re.compile(r"[0-9A-Za-z々ぁ-ゖァ-ヺー㐀-䶿一-鿿]+")


# {"責務":{"_check_name":"利用者の名前が 1〜20 文字で、使える文字だけかを確かめる"},
#  "処理":["文字列であり空でないかを確かめる","20 文字以内かを確かめる","使える文字だけからなるかを正規表現で確かめる"],
#  "引数":{"name":"利用者の名前"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"空・21 文字以上・記号や空白を含む・文字列でない"}}
def _check_name(name):
    if not isinstance(name, str) or name == "":
        raise ValueError("名前は空にできません")
    if len(name) > MAX_NAME_LEN:
        raise ValueError("名前は 20 文字以内にしてください")
    if not _NAME_RE.fullmatch(name):
        raise ValueError("名前に使えるのは英数字・ひらがな・カタカナ・漢字だけです")


# {"責務":{"_check_root":"保存先が文字列で、既存のフォルダかを確かめる"},
#  "処理":["文字列であり空でないかを確かめる","os.path.isdir で既存のフォルダかを確かめる"],
#  "引数":{"root":"保存先のフォルダのパス"},
#  "戻り値":{"型":"なし"},
#  "副作用":{},
#  "エラー":{"ValueError":"文字列でない・空・フォルダが無い"}}
def _check_root(root):
    if not isinstance(root, str) or root == "":
        raise ValueError("保存先のパスを指定してください")
    if not os.path.isdir(root):
        raise ValueError("保存先のフォルダが存在しません")


# {"責務":{"_check_data":"読み込んだ保存内容が想定の形かを確かめ、壊れていれば ValueError にする"},
#  "処理":["トップレベルが辞書で profiles が一覧かを確かめる","各項目の名前と保存先の型と形式を確かめる","名前の重複を弾く"],
#  "引数":{"data":"json.load の結果"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"形式が想定と違う、または名前が重複している"}}
def _check_data(data):
    if not isinstance(data, dict) or not isinstance(data.get("profiles"), list):
        raise ValueError("保存ファイルの形式が壊れています")
    seen = set()
    for entry in data["profiles"]:
        if not isinstance(entry, dict):
            raise ValueError("保存ファイルの項目が壊れています")
        name = entry.get("name")
        try:
            _check_name(name)
        except ValueError as e:
            raise ValueError("保存ファイルの名前が壊れています") from e
        if not isinstance(entry.get("root"), str):
            raise ValueError("保存ファイルの保存先が壊れています")
        if name in seen:
            raise ValueError("保存ファイルに同じ名前が重複しています")
        seen.add(name)


# {"責務":{"_load":"保存ファイルを読み、内容を検査して返す。ファイルが無ければ空の内容を返す"},
#  "処理":["ファイルが無ければ空の内容を返す","JSON として読み、壊れていれば ValueError にする","_check_data で形を確かめる"],
#  "引数":{"store_path":"保存ファイルのパス"},
#  "戻り値":{"型":"辞書 {version, profiles}"},
#  "副作用":{},
#  "エラー":{"ValueError":"JSON が壊れている・形式が想定と違う"}}
def _load(store_path):
    if not os.path.exists(store_path):
        return {"version": 1, "profiles": []}
    try:
        with open(store_path, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError("保存ファイルが壊れています（JSON として読めません）") from e
    _check_data(data)
    return data


# {"責務":{"add":"利用者の名前と保存先のフォルダを検査し、保存ファイルへ登録する"},
#  "処理":["名前を検査する（1〜20 文字、使える文字だけ）","保存先が既存のフォルダかを検査する（絶対パスにそろえる）","同じ名前が無いことを確かめ、登録して保存する"],
#  "引数":{"store_path":"保存ファイルのパス（呼び出し側が指定する）","name":"利用者の名前","root":"その利用者の保存先のフォルダ"},
#  "戻り値":{"型":"辞書 {name, root}"},
#  "副作用":{"ファイル":"store_path を原子的に置き換える（入力が不正なら書かない）"},
#  "エラー":{"ValueError":"名前の不正、同じ名前の重複、保存先の不正、保存ファイルの破損"}}
def add(store_path, name, root):
    _check_name(name)
    _check_root(root)
    data = _load(store_path)
    if any(entry["name"] == name for entry in data["profiles"]):
        raise ValueError("同じ名前が既に登録されています")
    entry = {"name": name, "root": os.path.abspath(root)}
    data["profiles"].append(entry)
    atomic_write_json(store_path, data, ensure_ascii=False, indent=2)
    return {"name": entry["name"], "root": entry["root"]}


# {"責務":{"list_all":"登録されている名前と保存先の一覧を、登録順に返す"},
#  "処理":["保存内容を読む（ファイルが無ければ空）","登録順のまま、名前と保存先の辞書の一覧にする"],
#  "引数":{"store_path":"保存ファイルのパス"},
#  "戻り値":{"型":"一覧（各要素は辞書 {name, root}）"},
#  "副作用":{},
#  "エラー":{"ValueError":"保存ファイルの破損"}}
def list_all(store_path):
    data = _load(store_path)
    return [{"name": entry["name"], "root": entry["root"]} for entry in data["profiles"]]


# {"責務":{"root_of":"指定した名前の保存先のフォルダを返す"},
#  "処理":["保存内容を読む","名前が一致する項目の保存先を返す"],
#  "引数":{"store_path":"保存ファイルのパス","name":"利用者の名前"},
#  "戻り値":{"型":"文字列（保存先のフォルダの絶対パス）"},
#  "副作用":{},
#  "エラー":{"KeyError":"未登録の名前","ValueError":"保存ファイルの破損"}}
def root_of(store_path, name):
    data = _load(store_path)
    for entry in data["profiles"]:
        if entry["name"] == name:
            return entry["root"]
    raise KeyError(name)
