# 最良の向き（min か max）の検査（utility_best_metric_mode_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_best_metric_mode_check.neo_best_metric_mode_check の入出力を、操作の形（dict で受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名 mode のキーを params から取り出す。無ければ ValueError","型ヒントが str なのに値が str でなければ ValueError","関数の戻り値が dict でなければ {\"result\": 戻り値} に包んで返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"params が dict でない時","ValueError":"必要なキーが無い時、または型が合わない時"}}
from neo_best_metric_mode_check import neo_best_metric_mode_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_best_metric_mode_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 関数の引数名（params から取り出すキー）
_ARG_NAME = "mode"

# 関数の型ヒント（この型でなければ ValueError にする）
_ARG_TYPE = str


# {"責務":"最良の向きの検査を行い、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","mode のキーが無ければ ValueError","mode が str でなければ ValueError","検査関数の結果が dict なら、そのまま返す。dict でなければ {\"result\": 結果} に包む"],"引数":{"params":"mode を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"検査関数の戻り値、または {\"result\": 戻り値}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"mode が無い時、または str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必要なキーが無ければ ValueError にする
    if _ARG_NAME not in params:
        raise ValueError("params に %s がありません" % _ARG_NAME)
    value = params[_ARG_NAME]

    # 型ヒントに合わない値は ValueError にする（検査関数の TypeError より前に判定する）
    if not isinstance(value, _ARG_TYPE):
        raise ValueError("%s は %s で指定してください: %s" % (_ARG_NAME, _ARG_TYPE.__name__, type(value).__name__))

    result = neo_best_metric_mode_check(value)

    # 戻り値が dict ならそのまま返し、そうでなければ result のキーに包む
    if isinstance(result, dict):
        return result
    return {"result": result}
