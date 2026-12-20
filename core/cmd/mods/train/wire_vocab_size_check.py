# 語彙サイズの検査（utility_vocab_size_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_vocab_size_check の検査結果を、操作の入出力の形（params の size を受け、検査結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","size が無い・int でない（bool を除く）時は ValueError にする","neo_vocab_size_check(size) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"params に size が無い、または int でない時"}}
from neo_vocab_size_check import neo_vocab_size_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_vocab_size_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params の size で語彙サイズを検査し、検査結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","size が無い、または int でない（bool を除く）なら ValueError","neo_vocab_size_check(size) の結果をそのまま返す"],"引数":{"params":"size（int）を含む dict か省略。呼び出し元の dict は変更しない"},"戻り値":{"型":"dict","内容":"neo_vocab_size_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"size が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し元の dict は読むだけで変更しない）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # size は必須で、bool を除く int でなければならない
    if "size" not in params:
        raise ValueError("size が必要です")
    size = params["size"]
    if isinstance(size, bool) or not isinstance(size, int):
        raise ValueError("size は int で指定してください: %s" % type(size).__name__)

    # 検査結果は neo_vocab_size_check が新しい dict として返すため、そのまま渡す
    return neo_vocab_size_check(size)
