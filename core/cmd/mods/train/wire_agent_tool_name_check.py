# 道具の名前の検査を行う操作（utility_agent_tool_name_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_tool_name_check の判定を、操作の入出力の形（dict で受けて判定結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params に name が無い、または str でなければ ValueError にする","neo_agent_tool_name_check(name) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"params に name が無い時、または name が str でない時"}}
from neo_agent_tool_name_check import neo_agent_tool_name_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_tool_name_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"道具の名前を検査し、判定結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","name が無い、または str でなければ ValueError","neo_agent_tool_name_check(name) の結果をそのまま返す"],"引数":{"params":"name（str）を持つ dict。省略不可の name を含む。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"name が無い時、または name が str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # name が無い、または str でない時は呼び出し側の指定ミスとして ValueError にする
    if "name" not in params:
        raise ValueError("params に name を指定してください")
    name = params["name"]
    if not isinstance(name, str):
        raise ValueError("name は str にしてください: %s" % type(name).__name__)

    # 判定は neo_agent_tool_name_check に任せ、その結果をそのまま返す
    return neo_agent_tool_name_check(name)
