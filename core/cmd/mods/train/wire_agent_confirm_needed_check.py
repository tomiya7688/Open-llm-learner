# 承認が必要かを確かめる操作（utility_agent_confirm_needed_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_confirm_needed_check の判定を、操作の入出力の形（dict で受けて判定結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","irreversible と approved の両方が無い、または bool でなければ ValueError にする","neo_agent_confirm_needed_check(irreversible, approved) の結果を、そのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"irreversible または approved が無い、または bool でない時"}}
from neo_agent_confirm_needed_check import neo_agent_confirm_needed_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_confirm_needed_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 必須の引数名（この順に検査する）
_REQUIRED_KEYS = ("irreversible", "approved")


# {"責務":"取り消し可否と承認の有無から、承認が必要かの判定結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","irreversible と approved を取り出し、無い・bool でないなら ValueError","neo_agent_confirm_needed_check の結果をそのまま返す"],"引数":{"params":"irreversible と approved を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_confirm_needed_check の判定結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"irreversible または approved が無い、または bool でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の引数を順に確かめる（無い・bool でない時は ValueError）
    values = {}
    for key in _REQUIRED_KEYS:
        if key not in params:
            raise ValueError("%s は必須です" % key)
        value = params[key]
        if not isinstance(value, bool):
            raise ValueError("%s は bool で指定してください: %s" % (key, type(value).__name__))
        values[key] = value

    # 判定本体の結果を、新しい dict として呼び出し側へ返す（判定結果は呼び出し側の値と共有しない）
    return dict(neo_agent_confirm_needed_check(values["irreversible"], values["approved"]))
