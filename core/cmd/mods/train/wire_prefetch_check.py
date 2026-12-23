# 先読み計画の的中率（neo_prefetch_check.hit_rate）を、呼び出し側の規格（dict で受けて dict で返す）に合わせて包む薄い層。
# {"責務":{"module":"neo_prefetch_check.hit_rate を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は int の型違いとして扱う）","hit_rate() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または配列の型が違う時。配列の要素の検査は neo 側の例外（TypeError・ValueError）をそのまま出す"}}
import inspect
import typing

from neo_prefetch_check import hit_rate

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_prefetch_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = hit_rate


# {"責務":"型ヒントが配列（list）の時に、値が list かを確かめる","処理":["型ヒントの origin が list か確かめる","値が list でなければ ValueError にする"],"引数":{"name":"エラー文に出す引数名","expected":"型ヒント（list[...] など）","value":"確かめる値"},"戻り値":"なし（不正な時は例外を投げる）","副作用":"なし","エラー":{"ValueError":"値が list でない時"}}
def _check_list(name: str, expected, value) -> None:
    # list[...] の形なら origin が list になる。bare な list も同じく扱う
    origin = typing.get_origin(expected) or expected
    if origin is list and not isinstance(value, list):
        raise ValueError("%s の型が合いません: list を期待しましたが %s でした" % (name, type(value).__name__))


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ既定値の有無で ValueError か省略を決める","配列の型ヒントは _check_list で確かめる","型ヒントが int なのに値が bool の時は、型違いとして ValueError にする","その他の単純な型ヒントは isinstance で確かめ、違えば ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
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
        expected = hints.get(name, inspect.Parameter.empty)
        if expected is not inspect.Parameter.empty:
            # 配列の型ヒント（list[dict] など）は list かだけを確かめる
            if typing.get_origin(expected) is list or expected is list:
                _check_list(name, expected, value)
            elif isinstance(expected, type):
                # bool は int の部分型だが、整数の引数としては型違いにする
                if expected is int and isinstance(value, bool):
                    raise ValueError("%s の型が合いません: int を期待しましたが bool でした" % name)
                if not isinstance(value, expected):
                    raise ValueError(
                        "%s の型が合いません: %s を期待しましたが %s でした"
                        % (name, expected.__name__, type(value).__name__)
                    )
        kwargs[name] = value
    return kwargs


# {"責務":"先読みの的中率を計算し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、hit_rate() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"prefetch（先読みの配列）と use_sequence（使用順の配列）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"hit_rate の結果（的中率）を result に包んだ dict"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または配列の型が合わない時"}}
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
    # dict 以外（的中率の小数など）は {"result": 戻り値} に包む
    return {"result": result}
