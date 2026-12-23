# 予定の時刻の知らせ（reminder.py の add・due・list_all）を、呼び出し側の規格（dict で受けて dict で返す）に合わせて包む薄い層（utility_reminder_op）。
# {"責務":{"module":"reminder の add・due・list_all を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が dict でなければ TypeError にする","action（add・due・list_all のどれか）と path（文字列）を検査する","action ごとに必要なキー（add は at と text、due は now）の有無と型を検査する","reminder の関数を呼び、戻り値を {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"action が add または due の時だけ、path を reminder の規則どおり原子的に書き換える","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"action・path・必須キーが無い時、型が合わない時、または reminder の関数が時刻や文言の誤り・保存ファイルの破損を検出した時"}}
import os

import reminder

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_reminder_op"

# 予定の保存先の置き場（利用者のホーム配下に固定する。画面から任意の場所へは書かせない）
_STORE_DIR = os.path.join(os.path.expanduser("~"), ".llm-learner", "reminders")


# {"責務":"画面から来た保存先の名前を、固定の保存フォルダの中のファイルへ写す","処理":["名前が区切り文字・絶対パス・ドライブ記号・. と .. を含むなら ValueError にする","保存フォルダが無ければ作る","保存フォルダと名前を結んだパスを返す"],"引数":{"name":"画面から来たファイル名（str）"},"戻り値":"保存フォルダの中のパス（str）","副作用":{"ファイル":"保存フォルダを作ることがある"},"エラー":{"ValueError":"名前が不正な時"},"補足":"任意の場所に書けないようにするための唯一の入口"}
def _store_path(name: str) -> str:
    # 区切り文字や絶対パスを含む名前は拒否する
    if os.sep in name or "/" in name or "\\" in name or ":" in name or os.path.isabs(name):
        raise ValueError("path は保存フォルダの中のファイル名だけで指定してください")
    if name in (".", ".."):
        raise ValueError("path に . や .. は使えません")
    # 保存フォルダが無ければ作る
    os.makedirs(_STORE_DIR, exist_ok=True)
    return os.path.join(_STORE_DIR, name)

# 操作の種類と、その操作に必要なキーの対応（型の検査は _check_action で行う）
_ACTION_KEYS = {
    "add": ("at", "text"),
    "due": ("now",),
    "list_all": (),
}


# {"責務":"action が既知の操作の名前で、path が空でない文字列かを検査する","処理":["action が文字列で _ACTION_KEYS にあるかを確かめる","path が空でない文字列かを確かめる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"str","内容":"検査を通った action"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"action が未知・型違い、または path が空・型違い"}}
def _check_action_and_path(params: dict) -> str:
    # 操作の種類は既知の三つに限る
    action = params.get("action")
    if not isinstance(action, str) or action not in _ACTION_KEYS:
        raise ValueError("action は add・due・list_all のどれかで指定してください")
    # 保存先のパスは空でない文字列にする
    path = params.get("path")
    if not isinstance(path, str) or path.strip() == "":
        raise ValueError("path は空でない文字列で指定してください")
    return action


# {"責務":"操作の種類に必要なキーが揃い、文字列の型であることを確かめる","処理":["action に必要なキーを順に調べ、欠けていれば ValueError にする","値が文字列でなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない","action":"検査済みの操作の種類"},"戻り値":{"型":"なし","内容":"検査を通れば何も返さない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または値が文字列でない時"}}
def _check_required(params: dict, action: str) -> None:
    for key in _ACTION_KEYS[action]:
        if key not in params:
            raise ValueError("必須のキーがありません: " + key)
        if not isinstance(params[key], str):
            raise ValueError(key + " は文字列で指定してください")


# {"責務":"リマインダーの追加・判定・一覧を、操作の規格（dict の入出力）で行う","処理":["params が dict でなければ TypeError にする","action と path を検査する","action に必要なキーを検査する","action に応じて reminder の関数を呼び、結果を {\"result\": 戻り値} に包む"],"引数":{"params":"action（add・due・list_all）と path（保存先）を持つ dict。add は at と text、due は now を追加で持つ。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"result\": add は {id, at, text}、due と list_all は項目の一覧}"},"副作用":{"ファイル":"add は項目を追加して保存し、due は該当があれば通知済みの印を保存する","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"検査で誤りと判定した時、または reminder の関数が誤りと判定した時"}}
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    action = _check_action_and_path(params)
    _check_required(params, action)
    # 保存先は固定の保存フォルダの中だけに限る
    path = _store_path(params["path"])

    # 操作ごとに reminder の関数を呼ぶ。時刻と文言の検査は reminder に任せる
    if action == "add":
        return {"result": reminder.add(path, params["at"], params["text"])}
    if action == "due":
        return {"result": reminder.due(path, params["now"])}
    return {"result": reminder.list_all(path)}
