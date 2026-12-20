# 道具の引数の数の上限判定（utility_agent_tool_arg_count_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_tool_arg_count_check の判定を、操作の入出力の形（params の dict から count と limit を取り出す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","count と limit が無い、または int（bool を除く）でなければ ValueError にする","neo_agent_tool_arg_count_check(count, limit) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"count または limit が無い、または int でない時"}}
from neo_agent_tool_arg_count_check import neo_agent_tool_arg_count_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_tool_arg_count_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params から count と limit を取り出して引数の数の上限を判定し、結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","count と limit の存在と型（int、bool を除く）を確かめ、外れたら ValueError","neo_agent_tool_arg_count_check の結果をそのまま返す"],"引数":{"params":"count と limit を持つ dict、または省略。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"count または limit が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # count と limit は必須で、bool を除く int である必要がある
    for key in ("count", "limit"):
        if key not in params:
            raise ValueError("%s は必須です" % key)
        value = params[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("%s は int である必要があります: %s" % (key, type(value).__name__))

    # 判定結果は neo 側の戻り値をそのまま返す（dict でなければそのまま返す）
    return neo_agent_tool_arg_count_check(params["count"], params["limit"])
