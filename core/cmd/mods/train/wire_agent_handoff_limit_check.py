# 引き継ぎの文字数の上限確認（utility_agent_handoff_limit_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_handoff_limit_check の結果を、操作の入出力の形（dict で length と limit を受けて結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","length と limit が無い、または int でない（bool を除く）時は ValueError にする","neo_agent_handoff_limit_check(length, limit) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"length または limit が無い、または int でない時"}}
from neo_agent_handoff_limit_check import neo_agent_handoff_limit_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_handoff_limit_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"引き継ぎの文字数が上限内かを確かめ、結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","length と limit を読み、無い・int でない時は ValueError","neo_agent_handoff_limit_check の結果をそのまま返す"],"引数":{"params":"length と limit を持つ dict。省略可だが省略時は length が無いため ValueError。中身は変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_handoff_limit_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"length または limit が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の length と limit を取り出し、無い・int でない（bool を除く）時は ValueError にする
    for key in ("length", "limit"):
        if key not in params:
            raise ValueError("%s は必須です" % key)
        value = params[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("%s は int で指定してください" % key)

    # 判定は neo_agent_handoff_limit_check に任せ、その結果をそのまま返す
    return neo_agent_handoff_limit_check(params["length"], params["limit"])
