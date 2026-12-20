# ベンチマーク名の形式を検査する操作（utility_bench_name_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_bench_name_check.neo_bench_name_check の結果を、操作の入出力の形（dict で受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params から name を取り出し、無ければ ValueError にする","name が None なら ValueError にする","neo_bench_name_check(name) を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包んで返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"params に name が無い時、または name が None の時"}}
from neo_bench_name_check import neo_bench_name_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_bench_name_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 関数の引数名（params から取り出すキー）
_ARG_NAME = "name"


# {"責務":"ベンチマーク名を検査し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","name を取り出し、無い・None なら ValueError","neo_bench_name_check(name) の結果を dict で返す（dict でなければ result で包む）"],"引数":{"params":"name を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_bench_name_check の結果の dict。dict でない時は {\"result\": 結果}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"name が無い時、または None の時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 関数の引数名のキーが無い時は呼べないので ValueError にする
    if _ARG_NAME not in params:
        raise ValueError("params に %s がありません" % _ARG_NAME)
    value = params[_ARG_NAME]
    # 型ヒントが無いため、None でないことだけを確かめる
    if value is None:
        raise ValueError("%s は None にできません" % _ARG_NAME)

    result = neo_bench_name_check(value)
    # 戻り値が dict でない時は、操作の規格（dict で返す）に合わせて包む
    if isinstance(result, dict):
        return result
    return {"result": result}
