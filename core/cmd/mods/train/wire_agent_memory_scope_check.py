# 記憶の範囲の確認（utility_agent_memory_scope_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_memory_scope_check の結果を、操作の入出力の形（dict で受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params の scope を取り出す（無い・str でなければ ValueError）","neo_agent_memory_scope_check(scope) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"scope が無い・str でない時"}}
from neo_agent_memory_scope_check import neo_agent_memory_scope_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_memory_scope_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"記憶の範囲を確認し、確認結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","scope が無い・str でなければ ValueError","neo_agent_memory_scope_check(scope) の結果を返す"],"引数":{"params":"scope（str）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"scope が無い・str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # scope は必須で、str でなければ確認できないため ValueError にする
    if "scope" not in params or not isinstance(params["scope"], str):
        raise ValueError("scope は str で必須です")

    # 判定は neo_agent_memory_scope_check に任せ、その結果をそのまま返す
    return neo_agent_memory_scope_check(params["scope"])
