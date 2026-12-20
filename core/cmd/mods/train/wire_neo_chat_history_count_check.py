# 会話履歴の件数チェック（neo_chat_history_count_check）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_chat_history_count_check の結果を、操作の入出力の形（params の count を読み、dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","count が無い・int（bool を除く）でない時は ValueError にする","neo_chat_history_count_check(count) を呼び、結果が dict でなければ {\"result\": 結果} で包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"count が無い、または int でない時"}}
from neo_chat_history_count_check import neo_chat_history_count_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_neo_chat_history_count_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params の count で会話履歴の件数チェックを行い、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","count が無い・int でない（bool を除く）なら ValueError","neo_chat_history_count_check(count) の結果を dict で返す（dict でなければ {\"result\": 結果} で包む）"],"引数":{"params":"count（int）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_chat_history_count_check の結果（dict）、または {\"result\": 結果}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"count が無い、または int（bool を除く）でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し側の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # count は必須。bool は int の下位型なので、型を厳しく確かめる
    if "count" not in params:
        raise ValueError("params に count を指定してください")
    count = params["count"]
    if type(count) is not int:
        raise ValueError("count は int で指定してください: %s" % type(count).__name__)

    result = neo_chat_history_count_check(count)
    # 戻り値は dict に揃える（dict 以外が返った時は包んで返す）
    if isinstance(result, dict):
        return result
    return {"result": result}
