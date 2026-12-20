# 時間の上限の種類（mode）を確認する操作（utility_agent_timeout_mode_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_timeout_mode_check の判定を、操作の入出力の形（dict で受けて mode を読み、判定結果の dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params に mode が無い、または str でなければ ValueError にする","neo_agent_timeout_mode_check(mode) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"params に mode が無い、または mode が str でない時"}}
from neo_agent_timeout_mode_check import neo_agent_timeout_mode_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_timeout_mode_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"時間の上限の種類を確認し、判定結果の dict をそのまま返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","mode が無い・str でなければ ValueError","neo_agent_timeout_mode_check(mode) の結果を返す"],"引数":{"params":"mode（str）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_timeout_mode_check の戻り値（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"mode が無い、または str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # mode は必須で、str でなければならない
    if "mode" not in params:
        raise ValueError("params には mode が必要です")
    mode = params["mode"]
    if not isinstance(mode, str):
        raise ValueError("mode は str にしてください: %s" % type(mode).__name__)

    # 判定の結果は呼び出し側へそのまま返す
    return neo_agent_timeout_mode_check(mode)
