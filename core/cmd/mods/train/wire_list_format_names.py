# 書式名の一覧を取り出す操作（utility_list_format_names_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"doc_tools.list_format_names の結果を、操作の入出力の形（dict で受けて names を持つ dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","list_format_names() を呼び、その結果を names として返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時"}}
from doc_tools import list_format_names

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_list_format_names_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"書式名の一覧を取り出し、names を持つ dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","list_format_names() の結果を {\"names\": 結果} で包む"],"引数":{"params":"空の dict か省略。中身は読まず変更もしない"},"戻り値":{"型":"dict","内容":"{\"names\": 書式名の list}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 書式名の一覧は list_format_names が新しい list として返すため、呼び出し側の値を共有しない
    return {"names": list_format_names()}
