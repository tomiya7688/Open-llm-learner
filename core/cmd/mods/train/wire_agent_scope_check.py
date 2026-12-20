# 対象が許可範囲に入るかを確かめる操作（utility_agent_scope_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_scope_check の結果を、操作の入出力の形（params の dict を受けて結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","target と allowed の有無と型を確かめ、足りなければ ValueError にする","neo_agent_scope_check(target, allowed) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"target や allowed が無い、または型が違う時"}}
from neo_agent_scope_check import neo_agent_scope_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_scope_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"対象 target が許可一覧 allowed に入るかを確かめ、その結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","target（str）と allowed（list）の有無と型を確かめ、違えば ValueError","neo_agent_scope_check の結果をそのまま返す"],"引数":{"params":"target（str）と allowed（list）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_scope_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"target が無い、または str でない時。allowed が無い、または list でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の項目が揃っていて、型が正しいかを確かめる
    if "target" not in params or not isinstance(params["target"], str):
        raise ValueError("target は必須で str にしてください")
    if "allowed" not in params or not isinstance(params["allowed"], list):
        raise ValueError("allowed は必須で list にしてください")

    # 判定の結果は新しい dict として返り、呼び出し側の params は変えない
    return neo_agent_scope_check(params["target"], params["allowed"])
