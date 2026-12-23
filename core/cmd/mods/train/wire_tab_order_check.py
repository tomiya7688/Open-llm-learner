# タブ順の重複を確かめる操作（utility_tab_order_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_tab_order_check.neo_tab_order_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（list[str] の要素が str でない時も型違いとする）","neo_tab_order_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時"}}
import inspect
import typing

from neo_tab_order_check import neo_tab_order_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_tab_order_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_tab_order_check


# {"責務":"値が型ヒントの型に合うかを確かめる（list[str] のような添字付きの型は、外側の型と要素の型を見る）","処理":["添字付きの型なら外側の型（list など）を取り出す","型ヒントが無い、または型として扱えない時は確かめない","int の時は bool を型違いにする","list の時は要素の型も確かめる"],"引数":{"name":"引数名（エラー文に使う）","expected":"型ヒント","value":"呼び出し側の値（変更しない）"},"戻り値":{"型":"なし","内容":"型が合えば何もしない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"型が合わない時"}}
def _check_type(name: str, expected, value) -> None:
    # 添字付きの型（list[str] など）は外側の型と引数の型に分ける
    # 型ヒントが無い時（inspect.Parameter.empty）は確かめない
    if expected is inspect.Parameter.empty:
        return
    origin = typing.get_origin(expected) or expected
    # 型として扱えない時は確かめない
    if not isinstance(origin, type):
        return
    # bool は int の部分型だが、整数の引数としては型違いにする
    if origin is int and isinstance(value, bool):
        raise ValueError("%s の型が合いません: int を期待しましたが bool でした" % name)
    if not isinstance(value, origin):
        raise ValueError(
            "%s の型が合いません: %s を期待しましたが %s でした"
            % (name, origin.__name__, type(value).__name__)
        )
    # list[X] の時は要素も X かを確かめる
    args = typing.get_args(expected)
    if origin is list and args and isinstance(args[0], type):
        for item in value:
            if not isinstance(item, args[0]):
                raise ValueError(
                    "%s の要素の型が合いません: %s を期待しましたが %s でした"
                    % (name, args[0].__name__, type(item).__name__)
                )


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","型ヒントに合うかを _check_type で確かめる","合えば関数へ渡す引数の dict に入れる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # 型ヒントが文字列になっていても解決した型を使う
    hints = typing.get_type_hints(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は、既定値が無ければ ValueError にする
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 型ヒントがあれば、その型に合うかを確かめる
        _check_type(name, hints.get(name, inspect.Parameter.empty), value)
        kwargs[name] = value
    return kwargs


# {"責務":"タブ順の重複を検査し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_tab_order_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"order（タブ名の list[str]）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_tab_order_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が合わない時、または neo 側で order が空と判定された時"}}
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
