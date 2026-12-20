"""度分秒から十進度へ変換する処理を、オペレーション入力の dict 経由で呼べるようにする薄い接続層。"""

from coordinate_tools import dms_to_decimal

# オペレーションの識別名
OP_NAME = "utility_dms_to_decimal_op"

# 必要なキーの一覧（この順で欠落を検査する）
_REQUIRED_KEYS = ("degrees", "minutes", "seconds", "hemisphere")


# {"責務":{"run":"params の度分秒と方位を dms_to_decimal に渡し、十進度を dict で返す"},
#  "処理":["params が dict か検査する","必要なキーが全て揃っているか検査する","params の値で dms_to_decimal を呼ぶ","結果を {\"decimal\": 結果} で返す"],
#  "引数":{"params":"degrees・minutes・seconds・hemisphere を含む dict"},
#  "戻り値":"{\"decimal\": 十進度の Decimal}",
#  "副作用":{"なし":"params は変更しない"},
#  "エラー":{"TypeError":"params が dict でない場合","ValueError":"必要なキーが欠けている場合、または dms_to_decimal が不正な値を検出した場合"}}
def run(params: dict) -> dict:
    # 入力は dict でなければならない
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")
    # 必要なキーが一つでも欠けていれば拒否する
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必要なキーがありません: {', '.join(missing)}")
    # 値は読むだけで、params 自体は書き換えない
    result = dms_to_decimal(
        params["degrees"],
        params["minutes"],
        params["seconds"],
        params["hemisphere"],
    )
    return {"decimal": result}
