# 特殊記号の検査結果（ok と problems）を、呼び出し側の規格（dict で受けて dict で返す）に合わせて包む薄い層（utility_special_token_check_op）。
# {"責務":{"module":"neo_special_token_check.special_token_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする","special_token_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時"}}
import inspect
import typing

from neo_special_token_check import special_token_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_special_token_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = special_token_check


# {"責務":"型ヒントを、値と照合できる形（型と要素の型）に分ける","処理":["list[X] などの汎用エイリアスは、外側の型（list）と要素の型（X）に分ける","普通の型はそのまま返す","型ヒントが無ければ None を返す"],"引数":{"hint":"型ヒント（型、汎用エイリアス、または無し）"},"戻り値":{"型":"tuple または None","内容":"(外側の型, 要素の型または None)。照合しない時は None"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"例外は出さない"}}
def _split_hint(hint):
    # 型ヒントが無い（空の宣言）時は照合しない
    if hint is inspect.Parameter.empty:
        return None
    # list[str] のような汎用エイリアスは、外側の型と要素の型に分ける
    origin = typing.get_origin(hint)
    if origin is list:
        args = typing.get_args(hint)
        item = args[0] if args else None
        return (list, item)
    # 普通の型（list、str など）はそのまま外側の型として扱う
    if isinstance(hint, type):
        return (hint, None)
    return None


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","型ヒントが int なのに値が bool の時は、型違いとして ValueError にする","型ヒントの外側の型と一致しなければ ValueError にする","list[X] の時は、要素がすべて X と一致しなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # neo 側が from __future__ import annotations を使うと型ヒントが文字列になるため、解決した型を使う
    hints = typing.get_type_hints(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 型ヒントを外側の型と要素の型に分けて、値と照合する
        split = _split_hint(hints.get(name, inspect.Parameter.empty))
        if split is not None:
            outer, item = split
            # bool は int の部分型だが、整数の引数としては型違いにする
            if outer is int and isinstance(value, bool):
                raise ValueError("%s の型が合いません: int を期待しましたが bool でした" % name)
            if not isinstance(value, outer):
                raise ValueError(
                    "%s の型が合いません: %s を期待しましたが %s でした"
                    % (name, outer.__name__, type(value).__name__)
                )
            # 要素の型が決まっていれば、要素もすべて確かめる
            if item is not None:
                for element in value:
                    if not isinstance(element, item):
                        raise ValueError(
                            "%s の要素の型が合いません: %s を期待しましたが %s でした"
                            % (name, item.__name__, type(element).__name__)
                        )
        kwargs[name] = value
    return kwargs


# {"責務":"特殊記号の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、special_token_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"tokens（list[str]）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"special_token_check の結果（ok と problems を持つ dict）、または {\"result\": 戻り値}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時"}}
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
    # dict 以外（一覧など）は {"result": 戻り値} に包む
    return {"result": result}
