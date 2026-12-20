# ファイルの各行を取り出す操作（utility_iter_lines_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"dataset_streaming.iter_lines の結果を、操作の入出力の形（dict で受けて lines を持つ dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","path は必須の空でない文字列として検査する","encoding は省略時 utf-8 とし、文字列でなければ ValueError にする","iter_lines(path, encoding) の各行を list にして lines として返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"path のファイルを読み取るだけで、書き込みはしない","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"path が無い・空・文字列でない時、encoding が文字列でない時、読めない時（iter_lines から伝播）"}}
from dataset_streaming import iter_lines

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_iter_lines_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"ファイルの各行を list にして、lines を持つ dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","path を必須の空でない文字列として検査する","encoding を取り出し、文字列でなければ ValueError","iter_lines の結果を list にして {\"lines\": 結果} で包む"],"引数":{"params":"path（必須の文字列）と encoding（省略時 utf-8）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"lines\": 行の list}"},"副作用":{"ファイル":"path を読み取るだけ","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"path が無い・空・文字列でない時、encoding が文字列でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # path は必須。無い・空・文字列でない場合は読む前に ValueError にする
    path = params.get("path")
    if not isinstance(path, str) or not path:
        raise ValueError("path は空でない文字列で指定してください")

    # encoding は省略時 utf-8。文字列以外は受け付けない
    encoding = params.get("encoding", "utf-8")
    if not isinstance(encoding, str):
        raise ValueError("encoding は文字列で指定してください")

    # 行は新しい list として作るため、呼び出し側の値を共有しない
    return {"lines": list(iter_lines(path, encoding))}
