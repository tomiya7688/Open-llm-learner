# 検証データの割合（ratio）が許容範囲（0.05 以上 0.3 以下）かを確かめる操作（utility_holdout_ratio_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_holdout_ratio_check.neo_holdout_ratio_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は型違い、int は float の欄に受け入れる）","neo_holdout_ratio_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時"}}
import inspect
import typing

from neo_holdout_ratio_check import neo_holdout_ratio_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_holdout_ratio_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_holdout_ratio_check


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","値が bool なら型違いとして ValueError にする（int と float の欄でも bool は受け入れない）","型ヒントが float の欄には int も受け入れ、float に変換して渡す","それ以外の型ヒントは値の型が一致しなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # neo 側が from __future__ import annotations を使うと型ヒントが文字列になるため、解決した型を使う
    hints = typing.get_type_hints(_TARGET)
    kwargs = {}
    for name in sig.parameters:
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if sig.parameters[name].default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # bool は int の部分型だが、数値の引数としては型違いにする
        if isinstance(value, bool):
            raise ValueError("%s の型が合いません: 数値を期待しましたが bool でした" % name)
        expected = hints.get(name, inspect.Parameter.empty)
        if expected is float and isinstance(value, int):
            # float の欄には int を受け入れ、float に変換して渡す
            value = float(value)
        elif expected is not inspect.Parameter.empty and isinstance(expected, type):
            if not isinstance(value, expected):
                raise ValueError(
                    "%s の型が合いません: %s を期待しましたが %s でした"
                    % (name, expected.__name__, type(value).__name__)
                )
        kwargs[name] = value
    return kwargs


# {"責務":"検証の割合の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_holdout_ratio_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"ratio（検証の割合、数値）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo の結果（ok と problems を持つ dict）。dict 以外は {\"result\": 値} に包む"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"ratio が無い時、または型が数値でない時（bool を含む）"}}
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
