# 画像の手数検査を行う操作（utility_chat_image_steps_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_chat_image_steps_check の結果を、操作の入出力の形（params の steps を読み、dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","steps が無い・int でない（bool を含む）時は ValueError にする","neo_chat_image_steps_check(steps) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"steps が無い、または int でない時"}}
from neo_chat_image_steps_check import neo_chat_image_steps_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_chat_image_steps_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params の steps を取り出し、画像の手数検査の結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","steps が無い、または int でない（bool を含む）なら ValueError","neo_chat_image_steps_check(steps) の結果を返す"],"引数":{"params":"steps（int）を持つ dict か省略。params 自体は変更しない"},"戻り値":{"型":"dict","内容":"neo_chat_image_steps_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"steps が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し元の dict は変更しない）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # steps は必須で、bool を除く int であることを確かめる
    if "steps" not in params:
        raise ValueError("params に steps が必要です")
    steps = params["steps"]
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise ValueError("steps は int で指定してください: %s" % type(steps).__name__)

    # 検査の結果（新しい dict）をそのまま返す
    return neo_chat_image_steps_check(steps)
