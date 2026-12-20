# エージェントの手順数チェック（neo_agent_step_limit_check）を、操作の規格（dict の params を受けて dict を返す）に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_step_limit_check の結果を、操作の入出力の形（params の steps と limit を読んで結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","steps と limit が無い、または bool を含む int 以外なら ValueError にする","neo_agent_step_limit_check(steps, limit) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"steps または limit が無い、または int でない時"}}
from neo_agent_step_limit_check import neo_agent_step_limit_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_step_limit_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"手順数が上限以下かを確かめ、結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","steps と limit の存在と int 型（bool を除く）を確かめる","neo_agent_step_limit_check の結果をそのまま返す"],"引数":{"params":"steps と limit を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": 上限以下なら True, \"problems\": 問題の一覧}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"steps または limit が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し元の dict は変更しない）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # steps と limit は必須で、int のみ受け付ける（bool は int として扱わない）
    for key in ("steps", "limit"):
        if key not in params:
            raise ValueError("%s は必須です" % key)
        value = params[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("%s は int で指定してください" % key)

    # 判定は neo_agent_step_limit_check に任せ、その結果をそのまま返す
    return neo_agent_step_limit_check(params["steps"], params["limit"])
