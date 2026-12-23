# タイムアウト秒の範囲検査（neo_timeout_range_check）を、呼び出し側の規格（dict で受けて dict で返す）に合わせて包む薄い層。
# {"責務":{"module":"neo_timeout_range_check.neo_timeout_range_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（float の引数には int も許し、bool は型違いとする）","neo_timeout_range_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時、または neo 側が NaN や無限大を検出した時"}}
import inspect
import typing

from neo_timeout_range_check import neo_timeout_range_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_timeout_range_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_timeout_range_check


# {"責務":"値が期待する型に合うかを判定する（float の引数には int も許し、bool は常に不可とする）","処理":["期待する型が float なら int と float を許す","期待する型が int なら int だけを許す","bool は int の部分型だが、数値の引数としては常に型違いにする","それ以外の型は isinstance で確かめる"],"引数":{"value":"呼び出し側が渡した値","expected":"関数の型ヒント（型）"},"戻り値":{"型":"bool","内容":"型が合う時 true、合わない時 false"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"例外は投げない"}}
def _type_ok(value, expected) -> bool:
    # bool は int の部分型なので、数値の引数としては先に弾く
    if isinstance(value, bool):
        return False
    # float の引数には int も許す（例: 60 は 60.0 と同じ扱い）
    if expected is float:
        return isinstance(value, (int, float))
    return isinstance(value, expected)


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無く既定値も無い引数は ValueError にする","型ヒントが type の時は _type_ok で型を確かめ、合わなければ ValueError にする","検査を通った値だけを新しい dict に入れる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む（呼び出し時に _TARGET を読むので差し替えにも追従する）
    sig = inspect.signature(_TARGET)
    # 型ヒントは解決済みの型を使う（文字列の型ヒントにも対応する）
    hints = typing.get_type_hints(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 型ヒントが型なら、その型に合うかを確かめる
        expected = hints.get(name, inspect.Parameter.empty)
        if expected is not inspect.Parameter.empty and isinstance(expected, type):
            if not _type_ok(value, expected):
                raise ValueError(
                    "%s の型が合いません: %s を期待しましたが %s でした"
                    % (name, expected.__name__, type(value).__name__)
                )
        kwargs[name] = value
    return kwargs


# {"責務":"タイムアウト秒が 0 より大きく 3600 以下かを検査し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_timeout_range_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"seconds（タイムアウト秒、int または float）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_timeout_range_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"seconds が無い時、型が合わない時（bool を含む）、または neo 側が NaN や無限大を検出した時"}}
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
