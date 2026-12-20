# エージェントの手順の並び順を確かめる操作（utility_agent_step_order_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_step_order_check の結果を、操作の入出力の形（dict で受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params に orders が無い、または list でなければ ValueError にする","neo_agent_step_order_check(orders) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"orders が無い、または list でない時"}}
from neo_agent_step_order_check import neo_agent_step_order_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_step_order_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"手順の並び順を確かめ、その結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","orders が無い、または list でなければ ValueError","neo_agent_step_order_check(orders) の結果を返す"],"引数":{"params":"orders を持つ dict。省略可。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_step_order_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"orders が無い、または list でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # orders は必須で、list で渡されていなければならない
    if "orders" not in params or not isinstance(params["orders"], list):
        raise ValueError("params['orders'] は list で指定してください")

    # 判定の結果をそのまま返す（params の中身は変更しない）
    return neo_agent_step_order_check(params["orders"])
