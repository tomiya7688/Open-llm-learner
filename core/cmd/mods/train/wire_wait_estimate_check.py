# 順番待ちの見積もり時間（wait_estimate.estimate_wait_seconds）を、呼び出し側の規格（dict で受けて dict で返す）に合わせて包む薄い層（wait_estimate_op）。
# {"責務":{"module":"wait_estimate.estimate_wait_seconds を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","seconds_per_iter（数または null）と waiting_count（整数）を params から取り出し、欠落と型違いは ValueError にする（bool は数の型違いとして扱う）","estimate_wait_seconds() を呼び、戻り値を {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時（bool を含む）、または推定の関数が件数・速度を誤りと判定した時"}}
import wait_estimate

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "wait_estimate_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"数の型（bool を除く int と float）か、null（None）かを判定する","処理":["None は null として許す","bool は数として拒否する","int と float の時だけ True を返す"],"引数":{"value":"params から取り出した値"},"戻り値":{"型":"bool","内容":"数または None の時は True"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"例外は投げず、判定結果だけを返す"}}
def _is_number_or_none(value) -> bool:
    # 速度が無い時は null で渡すため None は許す
    if value is None:
        return True
    # bool は int の部分型だが、数の引数としては型違いにする
    if isinstance(value, bool):
        return False
    return isinstance(value, (int, float))


# {"責務":"params から推定の引数を取り出し、型を検査する","処理":["seconds_per_iter が無ければ ValueError にする","seconds_per_iter が数または null でなければ ValueError にする","waiting_count が無ければ ValueError にする","waiting_count が bool または整数でなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"tuple","内容":"(seconds_per_iter, waiting_count)"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時（bool を含む）"}}
def _read_args(params: dict):
    # 1 反復の秒数は数か null（速度の記録が無い時）
    if "seconds_per_iter" not in params:
        raise ValueError("必須のキーがありません: seconds_per_iter")
    seconds = params["seconds_per_iter"]
    if not _is_number_or_none(seconds):
        raise ValueError("seconds_per_iter は数または null にしてください")
    # 待ちの件数は整数（bool は拒否）
    if "waiting_count" not in params:
        raise ValueError("必須のキーがありません: waiting_count")
    count = params["waiting_count"]
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("waiting_count は整数にしてください")
    return seconds, count


# {"責務":"待ちの秒数の推定を、操作の規格（dict の入出力）で行う","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_read_args で引数を取り出して検査する","estimate_wait_seconds を呼び、結果を {\"result\": 秒数} に包む"],"引数":{"params":"seconds_per_iter（数または null）と waiting_count（整数）を持つ dict か省略。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"result\": 推定の秒数（float）または None}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が合わない時、または推定の関数が誤りと判定した時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（その場合は必須キーが無いので ValueError になる）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    seconds, count = _read_args(params)
    # 推定は wait_estimate の関数に任せる（速度が None なら None のまま返る）
    result = wait_estimate.estimate_wait_seconds(seconds, count)
    return {"result": result}
