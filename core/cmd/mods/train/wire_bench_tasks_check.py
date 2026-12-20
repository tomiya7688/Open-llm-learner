# 課題一覧の検査（neo_bench_tasks_check）を、操作の入出力の形（dict で tasks を受け、判定結果の dict を返す）に包む薄い層。
# {"責務":{"module":"neo_bench_tasks_check の検査を、params の dict から tasks を取り出して呼ぶ操作として提供する"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","tasks が無い、または list でなければ ValueError にする","neo_bench_tasks_check(tasks) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"tasks が無い、または list でない時"}}
from neo_bench_tasks_check import neo_bench_tasks_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_bench_tasks_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params から tasks を取り出し、neo_bench_tasks_check の判定結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","tasks を必須の list として取り出し、違えば ValueError","neo_bench_tasks_check(tasks) の結果をそのまま返す"],"引数":{"params":"tasks を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_bench_tasks_check の戻り値"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"tasks が無い、または list でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # tasks は必須で、list でなければならない
    if "tasks" not in params:
        raise ValueError("tasks は必須です")
    tasks = params["tasks"]
    if not isinstance(tasks, list):
        raise ValueError("tasks は list で指定してください")

    # 判定は neo_bench_tasks_check に任せ、その結果をそのまま返す
    return neo_bench_tasks_check(tasks)
