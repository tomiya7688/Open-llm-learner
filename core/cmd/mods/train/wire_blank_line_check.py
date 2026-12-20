# 空行の割合を求める操作（utility_blank_line_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_blank_line_check.blank_line_check を呼び、params から lines を取り出して、操作の入出力の形（dict で受けて dict で返す）に合わせる"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","lines が無ければ ValueError にする","lines が list[str] でなければ ValueError にする","blank_line_check(lines) を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包んで返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"params が dict でない時","ValueError":"lines が無い時、または lines が list[str] でない時"}}
from neo_blank_line_check import blank_line_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_blank_line_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 関数の引数名（params から取り出すキー）。blank_line_check の引数名と揃えている
_ARG_NAME = "lines"


# {"責務":"params から lines を取り出して空行の割合を求め、dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","lines が無ければ ValueError","lines が list で、要素が全て str であることを確かめる","blank_line_check を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"lines を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"blank_line_check の結果の dict。dict でない時は {\"result\": 戻り値}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"lines が無い時、または lines が list[str] でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # キーが無い時は、どの引数が足りないかを示す ValueError にする
    if _ARG_NAME not in params:
        raise ValueError("params に %s がありません" % _ARG_NAME)
    lines = params[_ARG_NAME]

    # 型ヒントの list[str] に合わせ、list であり全要素が str であることを確かめる
    if not isinstance(lines, list):
        raise ValueError("%s は list[str] で指定してください" % _ARG_NAME)
    for index, item in enumerate(lines):
        if not isinstance(item, str):
            raise ValueError("%s[%d] は str で指定してください" % (_ARG_NAME, index))

    # 関数には新しい list を渡し、呼び出し側の値を共有しない
    result = blank_line_check(list(lines))
    # 戻り値が dict でない時は、規格どおり {"result": 戻り値} に包む
    if not isinstance(result, dict):
        return {"result": result}
    return result
