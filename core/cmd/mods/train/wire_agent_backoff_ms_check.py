# 待ち時間の検査（neo_agent_backoff_ms_check）を、操作の規格（params の dict を受けて dict を返す）に合わせて包む薄い層。
# {"責務":"neo_agent_backoff_ms_check を、params の dict から引数を取り出して呼ぶ操作に包む",
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数ごとに、params から同じ名前のキーを取り出して型ヒントを確かめる","関数を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）","_PARAMS":"関数の引数の一覧（名前と型ヒント）。import 時に一度だけ読む"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"params が dict でない時","ValueError":"必須の引数が無い時、または型が合わない時"}}
import inspect

from neo_agent_backoff_ms_check import neo_agent_backoff_ms_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_backoff_ms_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 関数の引数の一覧（名前と型ヒント）。関数の定義から import 時に一度だけ読む
_PARAMS = inspect.signature(neo_agent_backoff_ms_check).parameters


# {"責務":"引数 1 つの値が型ヒントに合うか確かめ、合わなければ ValueError にする","処理":["型ヒントが無ければ None でないことを確かめる","int なら int（bool を除く）、float なら int か float（bool を除く）を確かめる","それ以外は isinstance で確かめる"],"引数":{"name":"引数の名前（エラー文に使う）","annotation":"型ヒント（無い時は inspect.Parameter.empty）","value":"params から取り出した値"},"戻り値":{"型":"なし","内容":"合えば何もしない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"型が合わない時、または型ヒントが無いのに None の時"}}
def _check_value(name, annotation, value):
    # 型ヒントが無い引数は None でなければ受ける
    if annotation is inspect.Parameter.empty:
        if value is None:
            raise ValueError("引数 %s は None にできません" % name)
        return

    # bool は int の一種だが、数値の引数としては拒否する
    if annotation is float:
        ok = isinstance(value, (int, float)) and not isinstance(value, bool)
    elif annotation is int:
        ok = isinstance(value, int) and not isinstance(value, bool)
    else:
        ok = isinstance(value, annotation)

    if not ok:
        raise ValueError("引数 %s の型が合いません（期待: %s）" % (name, getattr(annotation, "__name__", annotation)))


# {"責務":"params から関数の引数を取り出して検査し、関数の結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","関数の引数ごとに、同じ名前のキーが無ければ ValueError、あれば型を確かめる","関数を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"引数名をキーにした dict。省略可。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数の戻り値（dict の時）、または {\"result\": 戻り値}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須の引数が無い時、型が合わない時、または関数が TypeError を出した時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 関数の引数を params から取り出し、型を確かめる（params は書き換えない）
    args = {}
    for name, param in _PARAMS.items():
        if name not in params:
            raise ValueError("必須の引数がありません: %s" % name)
        _check_value(name, param.annotation, params[name])
        args[name] = params[name]

    # 型ヒントの無い引数は関数側で型を確かめるため、その TypeError を規格どおり ValueError にする
    try:
        result = neo_agent_backoff_ms_check(**args)
    except TypeError as e:
        raise ValueError(str(e)) from e

    # 戻り値が dict でなければ、規格に合わせて包む
    if not isinstance(result, dict):
        return {"result": result}
    return result
