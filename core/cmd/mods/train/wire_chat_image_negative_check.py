# チャット画像の否定指示を点検する操作（utility_chat_image_negative_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_chat_image_negative_check の結果を、操作の入出力の形（params の negative を受け、点検結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params の negative が無い・文字列でない時は ValueError にする","neo_chat_image_negative_check(negative) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"negative が無い、または文字列でない時"}}
from neo_chat_image_negative_check import neo_chat_image_negative_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_chat_image_negative_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"否定の指示を点検し、点検結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","negative が無い・文字列でなければ ValueError","neo_chat_image_negative_check(negative) の結果を返す"],"引数":{"params":"negative（文字列）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_chat_image_negative_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"negative が無い、または文字列でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し元の dict は変更しない）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # negative は必須で、文字列でなければならない
    if "negative" not in params:
        raise ValueError("negative が必要です")
    negative = params["negative"]
    if not isinstance(negative, str):
        raise ValueError("negative は文字列にしてください: %s" % type(negative).__name__)

    # 点検結果は neo_chat_image_negative_check が新しい dict として返すため、そのまま返す
    return neo_chat_image_negative_check(negative)
