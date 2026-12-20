# 画像品質の検査操作（utility_chat_image_quality_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_chat_image_quality_check の結果を、操作の入出力の形（params の quality を受けて検査結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params の quality が無い・文字列でない時は ValueError にする","neo_chat_image_quality_check(quality) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"params に quality が無い、または文字列でない時"}}
from neo_chat_image_quality_check import neo_chat_image_quality_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_chat_image_quality_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"画像の品質を検査し、その結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","quality が無い・文字列でなければ ValueError","neo_chat_image_quality_check(quality) の結果を返す"],"引数":{"params":"quality（str）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_chat_image_quality_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"quality が無い、または str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # quality は必須で、文字列でなければならない
    if "quality" not in params:
        raise ValueError("params に quality を指定してください")
    quality = params["quality"]
    if not isinstance(quality, str):
        raise ValueError("quality は文字列にしてください: %s" % type(quality).__name__)

    # 検査の結果をそのまま返す（呼び出し側の params は変更しない）
    return neo_chat_image_quality_check(quality)
