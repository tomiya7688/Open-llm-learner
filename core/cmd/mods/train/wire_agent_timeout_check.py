# 道具の実行秒が上限以下かを検査する操作（utility_agent_timeout_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_timeout_check の結果を、操作の入出力の形（params の seconds と limit を受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","seconds と limit が無い、または bool を含む数値でない時は ValueError にする","数値を float に変換して neo_agent_timeout_check を呼び、その結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"seconds または limit が無い、または数値でない時"}}
from neo_agent_timeout_check import neo_agent_timeout_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_timeout_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params から seconds と limit を取り出し、道具の実行秒の上限検査を行う","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","seconds と limit の欠落・非数値は ValueError","数値を float にして neo_agent_timeout_check を呼ぶ"],"引数":{"params":"seconds と limit を含む dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_timeout_check の結果 {\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"seconds または limit が無い、または数値でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の数値を取り出す（欠落や bool・文字列は ValueError にする）
    values = {}
    for name in ("seconds", "limit"):
        if name not in params:
            raise ValueError(name + " は必須です")
        value = params[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(name + " は数値で指定してください")
        # 呼び出し先は float を要求するため、ここで変換する（呼び出し側の値は変えない）
        values[name] = float(value)

    return neo_agent_timeout_check(values["seconds"], values["limit"])
