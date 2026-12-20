# エージェント結果の書式を検査する操作（utility_agent_result_format_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_result_format_check.neo_agent_result_format_check の結果を、操作の入出力の形（dict で受けて返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params の fmt が無い、または str でなければ ValueError にする","neo_agent_result_format_check(fmt) を呼び、その結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"params に fmt が無い、または fmt が str でない時"}}
from neo_agent_result_format_check import neo_agent_result_format_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_result_format_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"エージェント結果の書式を検査し、その結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","fmt が無い、または str でなければ ValueError","neo_agent_result_format_check(fmt) の結果をそのまま返す"],"引数":{"params":"fmt（str）を含む dict か省略。params は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_result_format_check の結果（dict でなければそのまま返す）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"fmt が無い、または str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（渡された dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # fmt は検査の書式名なので、無い・str 以外の時は呼び出し側の誤りとして ValueError にする
    fmt = params.get("fmt")
    if not isinstance(fmt, str):
        raise ValueError("fmt は str で指定してください: %s" % type(fmt).__name__)

    # 検査の結果は neo 側の戻り値をそのまま返す（dict でない場合もそのまま返す）
    return neo_agent_result_format_check(fmt)
