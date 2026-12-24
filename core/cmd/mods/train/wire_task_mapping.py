# Task 定義・Dataset Mapping・プリセット推薦（U851）を、操作の規格（dict で受けて dict で返す）で呼ぶ薄い層（utility_dataset_mapping）。
# {"責務":{"module":"task_mapping の validate_task・recommend_presets・map_dataset を、action で選んで dict の入出力で呼ぶ"},
#  "処理":["params が dict でなければ TypeError にする","action（validate・recommend・map のどれか）を検査する","action ごとに必要なキーを検査する","task_mapping の関数を呼び、戻り値を dict にして返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"map の時だけ task_mapping.map_dataset が一時フォルダに行を書き、終了時に消す","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"action・必須キーが合わない時。task_mapping の誤りは trainer.InputError（ValueError の子）で返す"}}
import task_mapping

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_dataset_mapping"

# 操作の種類と、その操作に必要なキーの対応
_ACTION_KEYS = {
    "validate": ("task",),
    "recommend": ("task",),
    "map": ("rows", "mapping", "contract"),
}


# {"責務":"params が dict であることを確かめ、action を既知の操作として返す","処理":["params が dict でなければ TypeError にする","action が文字列で _ACTION_KEYS にあるかを確かめる","必須キーが無ければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"str","内容":"検査を通った action"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"action が無い・未知、または必須キーが無い時"}}
def _check_params(params):
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")
    action = params.get("action")
    if not isinstance(action, str) or action not in _ACTION_KEYS:
        raise ValueError("action は validate・recommend・map のどれかで指定してください")
    for key in _ACTION_KEYS[action]:
        if key not in params:
            raise ValueError("必須のキーがありません: " + key)
    return action


# {"責務":"Dataset Mapping の操作（validate・recommend・map）を一つ実行し、結果を dict にする","処理":["_check_params で action と必須キーを検査する","validate と recommend は task を task_mapping の関数に渡す","map は rows・mapping・contract を map_dataset に渡す","結果を {\"result\": 戻り値} に包む"],"引数":{"params":"action と必要なキーを持つ dict（task・rows・mapping・contract）"},"戻り値":{"型":"dict","内容":"{\"result\": 操作の結果}"},"副作用":{"ファイル":"map の時だけ一時フォルダを使う（task_mapping の規則に従う）","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"action・必須キーの誤り"}}
def run(params):
    action = _check_params(params)
    if action == "validate":
        return {"result": task_mapping.validate_task(params["task"])}
    if action == "recommend":
        return {"result": {"presets": task_mapping.recommend_presets(params["task"])}}
    return {"result": task_mapping.map_dataset(params["rows"], params["mapping"], params["contract"])}
