# $ と $$ の区切りの対応を調べる操作（utility_latex_math_delimiter_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"latex_math_delimiter_check の結果を、操作の入出力の形（text を持つ dict で受け、結果を dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params に text が無い、または文字列でなければ ValueError にする","latex_math_delimiter_check(text) を呼び、結果が dict でなければ {\"result\": 結果} で包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"params に text が無い、または text が文字列でない時"}}
from latex_math_delimiter_check import latex_math_delimiter_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_latex_math_delimiter_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"text の $ と $$ の区切りが対応しているかを調べ、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","text が無い、または文字列でなければ ValueError","latex_math_delimiter_check(text) の結果を dict で返す（dict でなければ result で包む）"],"引数":{"params":"text（文字列）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"latex_math_delimiter_check の結果（ok、open_count、close_count を持つ dict）、または {\"result\": 結果}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"text が無い、または文字列でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # text は必須の文字列。無い時と文字列でない時は同じ ValueError にする
    if "text" not in params or not isinstance(params["text"], str):
        raise ValueError("params[\"text\"] は文字列で指定してください")

    # 検査の結果は呼び出し側の params と共有しない（新しい値として返す）
    result = latex_math_delimiter_check(params["text"])
    if isinstance(result, dict):
        return result
    return {"result": result}
