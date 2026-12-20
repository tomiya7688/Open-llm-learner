# エージェントの記憶件数の上限確認（utility_agent_memory_limit_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_memory_limit_check の判定を、操作の入出力の形（dict で受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","count と limit が無い、または int（bool を除く）でなければ ValueError にする","neo_agent_memory_limit_check(count, limit) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"count または limit が無い、または int でない時"}}
from neo_agent_memory_limit_check import neo_agent_memory_limit_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_memory_limit_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"記憶件数と上限を受けて上限判定の結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","count と limit を取り出し、無い・int でなければ ValueError","neo_agent_memory_limit_check の結果をそのまま返す"],"引数":{"params":"count と limit を持つ dict。省略可。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"count または limit が無い、または int（bool を除く）でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # count と limit は必須で、bool を除く int でなければならない
    count = params.get("count")
    limit = params.get("limit")
    if "count" not in params or isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("count は int で指定してください")
    if "limit" not in params or isinstance(limit, bool) or not isinstance(limit, int):
        raise ValueError("limit は int で指定してください")

    # 判定は neo_agent_memory_limit_check の結果をそのまま返す
    return neo_agent_memory_limit_check(count, limit)
