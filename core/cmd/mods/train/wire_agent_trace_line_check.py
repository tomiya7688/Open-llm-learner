# エージェントの記録 1 行の検査（neo_agent_trace_line_check）を、操作の入出力の形（dict で line を受け、判定結果を返す）に包む薄い層。
# {"責務":{"module":"neo_agent_trace_line_check の判定を、params の dict から line を取り出して呼ぶ操作として提供する"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","line が無い、または str でなければ ValueError にする","neo_agent_trace_line_check(line) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"line が無い、または str でない時"}}
from neo_agent_trace_line_check import neo_agent_trace_line_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_trace_line_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params から line を取り出し、neo_agent_trace_line_check の判定結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","line を必須の str として取り出し、違えば ValueError","neo_agent_trace_line_check(line) の結果をそのまま返す"],"引数":{"params":"line を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_trace_line_check の戻り値 {\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"line が無い、または str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # line は必須で、str でなければならない
    line = _required_str(params, "line")

    # 判定は neo_agent_trace_line_check に任せ、その結果をそのまま返す
    return neo_agent_trace_line_check(line)


# {"責務":"params から必須の str を一つ取り出す","処理":["キーが無ければ ValueError","値が str でなければ ValueError","問題が無ければ値を返す"],"引数":{"params":"取り出し元の dict。変更しない","key":"取り出すキーの名前"},"戻り値":{"型":"str","内容":"params[key] の値"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"キーが無い、または str でない時"}}
def _required_str(params: dict, key: str) -> str:
    # キーが無い時は必須の項目が欠けているため ValueError にする
    if key not in params:
        raise ValueError("%s は必須です" % key)
    value = params[key]
    # str 以外（数値や bool を含む）は記録の行として扱えないため ValueError にする
    if not isinstance(value, str):
        raise ValueError("%s は str で指定してください" % key)
    return value
