# エージェントの記憶の鍵を確認する操作（utility_agent_memory_key_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_memory_key_check の結果を、操作の入出力の形（params の dict で key を受け、確認結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params に key が無い、または str でなければ ValueError にする","neo_agent_memory_key_check(key) を呼び、その結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"params に key が無い、または key が str でない時"}}
from neo_agent_memory_key_check import neo_agent_memory_key_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_memory_key_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"記憶の鍵が規則に合うかを確認し、確認結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","key が無い、または str でなければ ValueError","neo_agent_memory_key_check(key) の結果をそのまま返す"],"引数":{"params":"key（str）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"key が無い、または str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # key は必須で、str でなければ確認できないので ValueError にする
    if "key" not in params:
        raise ValueError("params に key が必要です")
    key = params["key"]
    if not isinstance(key, str):
        raise ValueError("key は str で指定してください: %s" % type(key).__name__)

    # 判定は neo 側に任せ、その結果をそのまま返す
    return neo_agent_memory_key_check(key)
