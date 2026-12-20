# エージェントの道具の数が上限以下かを調べる操作（utility_agent_tool_count_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_tool_count_check の結果を、操作の入出力の形（tool_count と limit を持つ dict で受けて、検査結果の dict をそのまま返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","tool_count と limit が無い、または bool を含めて int でない時は ValueError にする","neo_agent_tool_count_check(tool_count, limit) を呼び、その結果を返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"tool_count または limit が無い、または int でない時"}}
from neo_agent_tool_count_check import neo_agent_tool_count_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_tool_count_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"道具の数と上限を受け取り、neo_agent_tool_count_check の検査結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","tool_count と limit を int（bool は除く）として取り出し、無い・int でなければ ValueError","neo_agent_tool_count_check の結果をそのまま返す"],"引数":{"params":"tool_count と limit を持つ dict。省略可。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"tool_count または limit が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の二つの値を取り出し、無い・int でない（bool を含む）時は ValueError にする
    values = {}
    for key in ("tool_count", "limit"):
        if key not in params:
            raise ValueError(key + " が必要です")
        value = params[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(key + " は int で指定してください")
        values[key] = value

    # 検査結果の dict はそのまま返す（params は読むだけで変更しない）
    return neo_agent_tool_count_check(values["tool_count"], values["limit"])
