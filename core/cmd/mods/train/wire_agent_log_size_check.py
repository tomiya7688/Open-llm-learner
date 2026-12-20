# エージェントの記録の行数が上限以下かを判定する操作（utility_agent_log_size_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_log_size_check の判定を、操作の入出力の形（dict で lines と limit を受けて判定結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","lines と limit が無い、または int（bool を除く）でなければ ValueError にする","neo_agent_log_size_check(lines, limit) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"lines または limit が無い、または int でない時"}}
from neo_agent_log_size_check import neo_agent_log_size_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_log_size_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"記録の行数と上限を受け取り、判定結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","lines と limit の存在と int 型を確かめ、無ければ ValueError","neo_agent_log_size_check の結果をそのまま返す"],"引数":{"params":"lines（int）と limit（int）を持つ dict。省略可。中身は変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"lines または limit が無い、または int でない時（bool を含む）"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の lines と limit を確かめる（無い、または int でない時は ValueError）
    for key in ("lines", "limit"):
        if key not in params:
            raise ValueError("%s は必須です" % key)
        value = params[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("%s は int で指定してください" % key)

    # 判定本体の結果をそのまま返す（判定は neo_agent_log_size_check に任せる）
    return neo_agent_log_size_check(params["lines"], params["limit"])
