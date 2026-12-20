# 外部へ送る設定の警告を取り出す操作（utility_external_send_warning_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"params の active_settings を external_send_warning に渡し、その結果を warning を持つ dict で返す"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","active_settings を取り出し、None か list・tuple・set・frozenset のどれかだけを受け付ける","external_send_warning(active_settings) の結果を {\"warning\": 結果} で包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"active_settings が None・list・tuple・set・frozenset のどれでもない時（文字列を含む）"}}
from data_locality import external_send_warning

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_external_send_warning_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# active_settings として受け付ける列の型（文字列は列として扱わない）
_ACCEPTED_SETTING_TYPES = (list, tuple, set, frozenset)


# {"責務":"active_settings を検査し、外部送信の警告を dict で返す","処理":["None はそのまま通す（既定の一覧を使う）","文字列などの列以外の型は ValueError","列なら external_send_warning に渡し、結果を {\"warning\": 結果} で包む"],"引数":{"active_settings":"有効な外部送信の設定の名前の列か None"},"戻り値":{"型":"dict","内容":"{\"warning\": 警告の文言または空文字}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"active_settings が None・list・tuple・set・frozenset のどれでもない時"}}
def _warning_for(active_settings):
    # None は既定の一覧を使う指定なので、そのまま判定に渡す
    if active_settings is None:
        return {"warning": external_send_warning(None)}
    # 文字列は列に見えるが、設定の名前の列ではないため受け付けない
    if not isinstance(active_settings, _ACCEPTED_SETTING_TYPES):
        raise ValueError("active_settings は None か列（list・tuple・set・frozenset）にしてください: %s" % type(active_settings).__name__)
    # 列は新しい tuple に写してから渡し、呼び出し側の値を変えないようにする
    return {"warning": external_send_warning(tuple(active_settings))}


# {"責務":"外部へ送る設定の警告を取り出し、warning を持つ dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","params から active_settings を読む（変更しない）","_warning_for で検査し、結果を返す"],"引数":{"params":"空の dict か省略。active_settings を持ってもよい。中身は変更しない"},"戻り値":{"型":"dict","内容":"{\"warning\": 警告の文言または空文字}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"active_settings が None・列のどれでもない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # active_settings が無ければ None として既定の一覧で判定する
    return _warning_for(params.get("active_settings"))
