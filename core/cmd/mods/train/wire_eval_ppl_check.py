# 困惑度の検査（neo_eval_ppl_check）を、呼び出し側の操作の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_eval_ppl_check.neo_eval_ppl_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数値の型違いとして扱い、int は float の枠に受けて float に変換する）","neo_eval_ppl_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時（neo 側の範囲外の値もそのまま ValueError）"}}
import inspect

from neo_eval_ppl_check import neo_eval_ppl_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_eval_ppl_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名は関数の宣言から読む
_TARGET = neo_eval_ppl_check

# 引数ごとの期待する型。neo 側は型ヒントを持たないため、ここで固定する（数値の枠は float）
_SLOT_TYPES = {"ppl": float, "limit": float}


# {"責務":"関数の引数名と期待する型から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","期待する型が float の時、bool は型違いとして ValueError にし、int は float に変換して受ける","期待する型の値でなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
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
        expected = _SLOT_TYPES.get(name)
        # 数値の枠（float）: bool は拒否し、int は float に変換して受ける
        if expected is float:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(
                    "%s の型が合いません: float を期待しましたが %s でした"
                    % (name, type(value).__name__)
                )
            value = float(value)
        kwargs[name] = value
    return kwargs


# {"責務":"困惑度の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_eval_ppl_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"ppl（困惑度、数値）と limit（上限、数値）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_eval_ppl_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が合わない時、または neo 側の範囲外の値の時"}}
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
