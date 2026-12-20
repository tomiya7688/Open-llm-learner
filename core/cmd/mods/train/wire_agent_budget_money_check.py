# 予算の残額チェック（utility_agent_budget_money_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_budget_money_check の結果を、操作の入出力の形（params の dict から value を受け、結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params に value が無ければ ValueError にする","neo_agent_budget_money_check(value) の結果をそのまま返す（値の型の検査は neo 側に任せる）"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時、または neo 側が value の型を拒否した時","ValueError":"params に value が無い時"}}
from neo_agent_budget_money_check import neo_agent_budget_money_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_budget_money_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"予算の残額を検査し、neo_agent_budget_money_check の結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","value が無ければ ValueError","value を neo_agent_budget_money_check に渡し、その結果を返す"],"引数":{"params":"value を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_budget_money_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時、または value の型が neo 側で拒否された時","ValueError":"params に value が無い時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # value は必須。無ければ値の検査へ進まず ValueError にする
    if "value" not in params:
        raise ValueError("params に value が必要です")

    # 値の型と範囲の検査は neo_agent_budget_money_check に任せ、その結果をそのまま返す
    result = neo_agent_budget_money_check(params["value"])
    return result
