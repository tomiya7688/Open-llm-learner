# 操作の確認チェック（neo_action_confirm_check）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_action_confirm_check の結果を、操作の入出力の形（params の action を受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","action が無い、または str でなければ ValueError にする","neo_action_confirm_check(action) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"action が無い、または str でない時"}}
from neo_action_confirm_check import neo_action_confirm_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_action_confirm_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"操作の確認が必要かを判定し、その結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","action が無い、または str でなければ ValueError","neo_action_confirm_check(action) の結果をそのまま返す"],"引数":{"params":"action（str）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_action_confirm_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"action が無い、または str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # action が無い、または文字列でない時は判定できないため ValueError にする
    if "action" not in params or not isinstance(params["action"], str):
        raise ValueError("params には str の action が必要です")

    # 判定の結果はそのまま返す（params は変更しない）
    return neo_action_confirm_check(params["action"])
