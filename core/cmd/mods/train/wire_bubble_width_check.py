# 発話の表示幅チェック（neo_bubble_width_check.check_bubble_width）を、操作の規格（params の dict で受けて dict で返す）に合わせて包む薄い層。
# {"責務":{"module":"neo_bubble_width_check.check_bubble_width を、操作の入出力の形（dict で受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、無ければ ValueError にする","型ヒントが int の時は int（bool を除く）を要求し、違えば ValueError にする","関数を呼び、戻り値が dict ならそのまま、dict でなければ {\"result\": 戻り値} に包んで返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"キーが無い時、または型ヒントの型と違う時"}}
import inspect

from neo_bubble_width_check import check_bubble_width

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_bubble_width_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 関数の引数の情報を一度だけ読んで保持する（引数名と型ヒントを使う）
_PARAM = inspect.signature(check_bubble_width).parameters
_ARG_NAME = next(iter(_PARAM))
_ARG_TYPE = _PARAM[_ARG_NAME].annotation


# {"責務":"発話の表示幅チェックを実行し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","関数の引数名のキーが無ければ ValueError","型ヒントが int なら bool を除く int であることを確かめる","関数の戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"空の dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数の戻り値（dict）か、{\"result\": 関数の戻り値}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必要なキーが無い時、または型が違う時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 関数の引数名と同じキーが無ければ値を決められないので ValueError にする
    if _ARG_NAME not in params:
        raise ValueError("params に %s が必要です" % _ARG_NAME)
    value = params[_ARG_NAME]

    # 型ヒントが int の時は bool を除く int だけを受け付ける
    if _ARG_TYPE is int and (isinstance(value, bool) or not isinstance(value, int)):
        raise ValueError("%s は int で指定してください: %s" % (_ARG_NAME, type(value).__name__))

    result = check_bubble_width(value)

    # 戻り値が dict ならそのまま返し、それ以外は result のキーに包む
    if isinstance(result, dict):
        return result
    return {"result": result}
