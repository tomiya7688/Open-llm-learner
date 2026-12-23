# 翻訳元の長さが上限以下かを確かめる操作（utility_translate_length_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# neo_translate_length_check は型ヒントを持たないため、引数の型は本モジュールの _DECLARED_TYPES で宣言する。
# {"責務":{"module":"neo_translate_length_check.neo_translate_length_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落は ValueError にする","宣言した型と合わない値（bool を含む int 違い、float 枠への int は許容）は ValueError にする","neo_translate_length_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）","_DECLARED_TYPES":"引数名から宣言した型への対応（neo 側に型ヒントが無いため本モジュールで持つ）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が宣言と合わない時、または neo 側で範囲外と判定された時"}}
import inspect

from neo_translate_length_check import neo_translate_length_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_translate_length_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数（neo 側の公開関数）
_TARGET = neo_translate_length_check

# neo 側に型ヒントが無いので、引数の型をここで宣言する（length と limit はどちらも整数）
_DECLARED_TYPES = {"length": int, "limit": int}


# {"責務":"関数の引数名と宣言した型から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無く既定値も無ければ ValueError にする","宣言した型が int の時は bool を型違いとして ValueError にする","宣言した型が float の時は int を許容し、それ以外の型違いは ValueError にする","宣言した型と合わなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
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
        # 宣言した型があれば、その型に合うかを確かめる
        expected = _DECLARED_TYPES.get(name)
        if expected is int:
            # bool は int の部分型だが、整数の引数としては型違いにする
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(
                    "%s の型が合いません: int を期待しましたが %s でした"
                    % (name, type(value).__name__)
                )
        elif expected is float:
            # float 枠には int も受け入れる（bool は除く）
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(
                    "%s の型が合いません: float を期待しましたが %s でした"
                    % (name, type(value).__name__)
                )
        elif expected is not None and not isinstance(value, expected):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, expected.__name__, type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"翻訳元の長さ検査の結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_translate_length_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"length（翻訳元の長さ、int、0 以上）と limit（上限、int、1 以上）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo の結果（ok と problems を持つ dict）、または dict 以外を包んだ {\"result\": 値}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が宣言と合わない時、または neo 側で範囲外と判定された時"}}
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
