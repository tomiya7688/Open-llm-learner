# チェックポイントの合計サイズが上限以下かを確かめる操作（utility_checkpoint_size_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_checkpoint_size_check.neo_checkpoint_size_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は int の型違いとして扱う）","check_checkpoint_size() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が _ARG_TYPES の型と合わない時"}}
import inspect

from neo_checkpoint_size_check import check_checkpoint_size

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_checkpoint_size_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名は関数の宣言から読む
_TARGET = check_checkpoint_size

# 型ヒントが無い引数の型を明示する（neo_checkpoint_size_check の 3 引数はいずれも整数）
_ARG_TYPES = {"size_bytes": int, "keep_count": int, "limit_bytes": int}


# {"責務":"関数の引数名と _ARG_TYPES の型から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","型が分かる引数で、値が bool の時は型違いとして ValueError にする","型が分かる引数で、値の型が一致しなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名を読む
    sig = inspect.signature(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # _ARG_TYPES に型があれば、その型に合うかを確かめる
        expected = _ARG_TYPES.get(name)
        if expected is not None:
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


# {"責務":"チェックポイントの合計が上限以下かを確かめ、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、check_checkpoint_size() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"size_bytes・keep_count・limit_bytes を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"check_checkpoint_size の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時、または範囲外の時（neo 側の ValueError）"}}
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
