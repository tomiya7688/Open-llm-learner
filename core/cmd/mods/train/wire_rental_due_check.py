# 貸し出し品の返却期限切れの一覧（utility_rental_due_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"rental_due.overdue を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が dict でなければ TypeError にする","loans と today が無い時と型が違う時は ValueError にする","overdue() を呼び、結果を {\"overdue\": 一覧} に包んで返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"loans・today が無い時、型が違う時、または貸し出しの中身・日付・日数が不正な時（overdue の検査）"}}
from rental_due import overdue

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_rental_due_op"

# 必須キーと、その型の対応（キーの順に検査する）
_REQUIRED = (("loans", list), ("today", str))


# {"責務":"params から必須キーを取り出し、欠落と型違いを日本語の ValueError にする","処理":["_REQUIRED の順にキーが有るかを確かめる","キーが無ければ ValueError にする","型が違えば ValueError にする（bool は str・list の型違いとして扱う）","検査を通った値を新しい dict にして返す"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"loans と today を持つ新しい dict"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _read_params(params: dict) -> dict:
    checked = {}
    for name, expected in _REQUIRED:
        # キーが無い時は欠落として拒否する
        if name not in params:
            raise ValueError("必須のキーがありません: %s" % name)
        value = params[name]
        # 型が違う時は型違いとして拒否する
        if not isinstance(value, expected):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, expected.__name__, type(value).__name__)
            )
        checked[name] = value
    return checked


# {"責務":"返却期限を過ぎた貸し出し品を求め、結果を {\"overdue\": 一覧} の dict で返す","処理":["params が dict でなければ TypeError にする","_read_params で loans と today を取り出して検査する","overdue() を呼び、その一覧を overdue キーに入れて返す"],"引数":{"params":"loans（item・lent_on・days を持つ dict の list）と today（YYYY-MM-DD）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"overdue\": [{\"item\": 品名, \"due\": 返却予定日}, ...]}（返却予定日の早い順）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が違う時、または貸し出し・日付・日数が不正な時"}}
def run(params: dict) -> dict:
    # params は必ず dict にする（None や list は呼び出し側の誤り）
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)
    checked = _read_params(params)
    # 期限切れの判定と貸し出しの中身の検査は rental_due 側で行う
    return {"overdue": overdue(checked["loans"], checked["today"])}
