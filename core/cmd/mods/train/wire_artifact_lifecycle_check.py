# 成果物の段階の操作（昇格・巻き戻し・整理の計画・整理の実行）を、操作の規格（dict で受けて dict で返す）で呼ぶ薄い層（utility_artifact_lifecycle_op）。
# {"責務":{"module":"artifact_lifecycle の promote・rollback・gc_plan・gc_apply を、action で選んで dict の入出力で呼ぶ"},
#  "処理":["params が dict でなければ TypeError にする","action（promote・rollback・gc_plan・gc_apply のどれか）を検査する","action ごとに必要なキーの有無と型を検査する","artifact_lifecycle の関数を呼び、戻り値を {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"action に応じて artifact_lifecycle の関数がフォルダの中のファイルを置き換える・消す（それぞれの関数の規則に従う）","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"action・必須キー・型が合わない時、または artifact_lifecycle の関数が外へのパス・リンク・重なりなどを検出した時"}}
import artifact_lifecycle

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_artifact_lifecycle_op"

# 操作の種類と、その操作に必要なキーの対応（型の検査は _check_required で行う）
_ACTION_KEYS = {
    "promote": ("candidate_dir", "canonical_dir"),
    "rollback": ("canonical_dir", "backup_dir"),
    "gc_plan": ("artifact_dirs", "keep_count"),
    "gc_apply": ("plan", "root"),
}


# {"責務":"action が既知の操作の名前かを検査する","処理":["action が文字列で _ACTION_KEYS にあるかを確かめる","既知なら action を返す"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"str","内容":"検査を通った action"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"action が無い・未知・型違いの時"}}
def _check_action(params):
    action = params.get("action")
    if not isinstance(action, str) or action not in _ACTION_KEYS:
        raise ValueError("action は promote・rollback・gc_plan・gc_apply のどれかで指定してください")
    return action


# {"責務":"文字列の値が空でないかを確かめる","処理":["値が文字列でなければ ValueError にする","空白だけなら ValueError にする","NUL を含めば ValueError にする"],"引数":{"key":"キーの名前（str）","value":"検査する値"},"戻り値":{"型":"なし","内容":"検査を通れば何も返さない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"文字列でない・空・NUL を含む時"}}
def _check_text(key, value):
    if not isinstance(value, str) or value.strip() == "" or "\0" in value:
        raise ValueError(f"{key} は空でない文字列（フォルダのパス）で指定してください")


# {"責務":"文字列の一覧（list）であることを確かめ、各項目を文字列として検査する","処理":["値が list でなければ ValueError にする","各項目を _check_text で検査する"],"引数":{"key":"キーの名前（str）","value":"検査する値"},"戻り値":{"型":"なし","内容":"検査を通れば何も返さない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"list でない、または項目が文字列でない時"}}
def _check_text_list(key, value):
    if not isinstance(value, list):
        raise ValueError(f"{key} は文字列の一覧（list）で指定してください")
    for item in value:
        _check_text(key + " の項目", item)


# {"責務":"action に必要なキーが揃い、型が合うかを確かめる","処理":["action ごとの必要なキーが無ければ ValueError にする","パスの値は文字列、一覧の値は list、件数は int（bool を除く）であることを確かめる","gc_apply の plan は dict であることを確かめる","省略できる protected・backup_dir は、あれば型を確かめる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない","action":"検査済みの操作の種類"},"戻り値":{"型":"なし","内容":"検査を通れば何も返さない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _check_required(params, action):
    for key in _ACTION_KEYS[action]:
        if key not in params:
            raise ValueError("必須のキーがありません: " + key)
    if action == "promote":
        _check_text("candidate_dir", params["candidate_dir"])
        _check_text("canonical_dir", params["canonical_dir"])
        if "backup_dir" in params:
            _check_text("backup_dir", params["backup_dir"])
    elif action == "rollback":
        _check_text("canonical_dir", params["canonical_dir"])
        _check_text("backup_dir", params["backup_dir"])
    elif action == "gc_plan":
        _check_text_list("artifact_dirs", params["artifact_dirs"])
        keep = params["keep_count"]
        if isinstance(keep, bool) or not isinstance(keep, int):
            raise ValueError("keep_count は整数で指定してください")
        if "protected" in params:
            _check_text_list("protected", params["protected"])
    else:
        if not isinstance(params["plan"], dict):
            raise ValueError("plan は dict（gc_plan の戻り値）で指定してください")
        _check_text("root", params["root"])


# {"責務":"成果物の昇格・巻き戻し・整理の計画・整理の実行を、操作の規格（dict の入出力）で行う","処理":["params が dict でなければ TypeError にする","action を検査する","action に必要なキーと型を検査する","action に応じて artifact_lifecycle の関数を呼び、結果を {\"result\": 戻り値} に包む"],"引数":{"params":"action（promote・rollback・gc_plan・gc_apply）を持つ dict。promote は candidate_dir と canonical_dir（backup_dir は省略可）、rollback は canonical_dir と backup_dir、gc_plan は artifact_dirs と keep_count（protected は省略可）、gc_apply は plan と root を持つ。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"result\": 関数の戻り値（dict）}"},"副作用":{"ファイル":"action に応じて artifact_lifecycle の関数の規則どおり、フォルダの中のファイルを置き換える・消す（gc_plan は読むだけ）","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"検査で誤りと判定した時、または artifact_lifecycle の関数が誤りと判定した時"}}
def run(params):
    # 辞書かどうかを先に確かめる
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    action = _check_action(params)
    _check_required(params, action)

    # 操作ごとに artifact_lifecycle の関数を呼ぶ。パスの外・リンク・重なりの検査は関数に任せる
    if action == "promote":
        return {"result": artifact_lifecycle.promote(
            params["candidate_dir"], params["canonical_dir"], params.get("backup_dir"))}
    if action == "rollback":
        return {"result": artifact_lifecycle.rollback(params["canonical_dir"], params["backup_dir"])}
    if action == "gc_plan":
        return {"result": artifact_lifecycle.gc_plan(
            params["artifact_dirs"], params["keep_count"], params.get("protected", []))}
    return {"result": artifact_lifecycle.gc_apply(params["plan"], params["root"])}
