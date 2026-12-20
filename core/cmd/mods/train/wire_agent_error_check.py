# 手順の失敗の種類の検査（utility_agent_error_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_error_check の検査を、操作の入出力の形（params の dict から kind を受け、検査結果を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","kind が無い・str でない時は ValueError にする","neo_agent_error_check(kind) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"kind が無い、または str でない時"}}
from neo_agent_error_check import neo_agent_error_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_error_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"手順の失敗の種類を検査し、その結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","kind が無い・str でなければ ValueError","neo_agent_error_check(kind) の結果をそのまま返す"],"引数":{"params":"kind を持つ dict。省略可。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_error_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"kind が無い、または str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # kind は必須で、文字列でなければならない
    if "kind" not in params:
        raise ValueError("params に kind を指定してください")
    kind = params["kind"]
    if not isinstance(kind, str):
        raise ValueError("kind は str で指定してください: %s" % type(kind).__name__)

    # 検査結果はそのまま返す（呼び出し側の params は共有しない）
    return neo_agent_error_check(kind)
