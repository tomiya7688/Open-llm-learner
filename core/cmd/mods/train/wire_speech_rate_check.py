# 読み上げ速度の検査（utility_speech_rate_check_op）を、呼び出し側の規格に合わせて包む薄い層。neo_speech_rate_check を dict の入出力で呼ぶ。
# {"責務":{"module":"neo_speech_rate_check.neo_speech_rate_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落は ValueError にする","型ヒントが float の引数は int も受け付け、bool は型違いとして ValueError にする","neo_speech_rate_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時"}}
import inspect
import typing

from neo_speech_rate_check import neo_speech_rate_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_speech_rate_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_speech_rate_check


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","型ヒントが float なら int と float を受け付け、bool は ValueError にする","型ヒントが int なら bool を除く int だけを受け付ける","その他の型ヒントは isinstance で確かめる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # 型ヒントが文字列になっても解決できるように、解決した型を使う
    hints = typing.get_type_hints(_TARGET)
    kwargs = {}
    for name in sig.parameters:
        # キーが無ければ ValueError にする（この操作の引数はすべて必須）
        if name not in params:
            raise ValueError("必須のキーがありません: %s" % name)
        value = params[name]
        expected = hints.get(name, object)
        # float の引数は int も受け付けるが、bool は数値として扱わない
        if expected is float:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(
                    "%s の型が合いません: float を期待しましたが %s でした"
                    % (name, type(value).__name__)
                )
        # int の引数は bool を除く int だけを受け付ける
        elif expected is int:
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(
                    "%s の型が合いません: int を期待しましたが %s でした"
                    % (name, type(value).__name__)
                )
        # その他の型ヒントは isinstance で確かめる
        elif isinstance(expected, type) and not isinstance(value, expected):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, expected.__name__, type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"読み上げ速度の検査を行い、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_speech_rate_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"rate（読み上げ速度の数値）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_speech_rate_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または rate の型が数値でない時（bool を含む）"}}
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
