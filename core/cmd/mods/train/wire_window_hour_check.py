# 学習の時間帯の窓判定（utility_window_hour_check_op）を、呼び出し側の規格（dict で受けて dict で返す）に合わせて包む薄い層。
# {"責務":{"module":"neo_window_hour_check.neo_window_hour_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名（start・end・now）と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は int の型違いとして扱う）","neo_window_hour_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が宣言と合わない時"}}
import inspect

from neo_window_hour_check import neo_window_hour_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_window_hour_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。neo 側は型ヒントを持たないため、引数の型はここの宣言表で定める
_TARGET = neo_window_hour_check

# 引数名ごとの宣言型（neo 側の検査は範囲のみで、型は確かめないため、ここで型違いを弾く）
_DECLARED_TYPES = {"start": int, "end": int, "now": int}


# {"責務":"関数の引数名と宣言型から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","宣言型が int なのに値が bool の時は、型違いとして ValueError にする","宣言型と値の型が一致しなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と既定値の有無を読む
    sig = inspect.signature(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 宣言型があれば、その型に合うかを確かめる
        expected = _DECLARED_TYPES.get(name)
        if expected is int and isinstance(value, bool):
            # bool は int の部分型だが、整数の引数としては型違いにする
            raise ValueError("%s の型が合いません: int を期待しましたが bool でした" % name)
        if expected is not None and not isinstance(value, expected):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, expected.__name__, type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"時間帯の窓の判定結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_window_hour_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"start・end・now（いずれも int の時）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_window_hour_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時、またはneo 側の範囲検査（0〜23 外）で失敗した時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 呼び出し用の引数は新しい dict に作り、params 自体は変更しない
    kwargs = _build_kwargs(params)
    result = _TARGET(**kwargs)

    # 戻り値が dict なら、そのまま返す
    if isinstance(result, dict):
        return result
    # dict 以外は {"result": 戻り値} に包む
    return {"result": result}
