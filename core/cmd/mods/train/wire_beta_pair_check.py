# 2 件のベータの組を判定する操作（utility_beta_pair_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_beta_pair_check.beta_pair_check の結果を、操作の入出力の形（dict で受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名 betas のキーを params から取り出し、無ければ ValueError にする","betas が list でなければ ValueError にする","beta_pair_check(betas) を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"betas のキーが無い時、または betas が list でない時"}}
from neo_beta_pair_check import beta_pair_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_beta_pair_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 関数の引数名（params から取り出すキー）
_ARG_NAME = "betas"


# {"責務":"params から betas を取り出して判定し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","betas が無ければ ValueError","betas が list でなければ ValueError","beta_pair_check の戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"betas を含む dict か省略。中身は変更しない"},"戻り値":{"型":"dict","内容":"beta_pair_check の結果（dict）、または {\"result\": 結果}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"betas が無い時、または list でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 関数の引数名に対応するキーが無ければ値の欠落として扱う
    if _ARG_NAME not in params:
        raise ValueError("params に %s がありません" % _ARG_NAME)
    betas = params[_ARG_NAME]

    # 型ヒント（list）と違う値は型違いとして ValueError にする
    if not isinstance(betas, list):
        raise ValueError("%s は list で指定してください: %s" % (_ARG_NAME, type(betas).__name__))

    # 呼び出し側の list を共有せず、新しい list で渡す
    result = beta_pair_check(list(betas))
    if isinstance(result, dict):
        return result
    return {"result": result}
