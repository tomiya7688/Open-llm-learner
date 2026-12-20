"""配布の確認 op（utility_license_check_op）。モデルのライセンス名を許可一覧と照合し、結果を辞書で返す配線層。"""

try:
    # パッケージとして読み込まれた時は相対 import を使う。
    from .model_license_check import check_model_license
except ImportError:
    # 同じフォルダをカレントにして直接読み込まれた時は絶対 import を使う。
    from model_license_check import check_model_license

# op の登録名。OPS への登録は親の作業で行う。
OP_NAME = "utility_license_check_op"


# {"責務": "配布の確認 op の入口として、params を検査し純粋関数の結果を辞書にして返す", "処理": "params が dict かと license_name の有無を確かめ、allowed が無ければ既定値（None）を渡して check_model_license を呼び、ok と message の辞書にする", "引数": "params は dict。license_name（必須、str）と allowed（任意、str のリスト）を含む", "戻り値": "{\"ok\": bool, \"message\": str} の dict", "エラー": "params が dict でない場合は TypeError。license_name が無い場合は ValueError。license_name・allowed の型不正は check_model_license の TypeError をそのまま伝える", "補足": "params は変更しない。判定ロジックは持たず model_license_check.check_model_license に任せる"}
def run(params: dict) -> dict:
    # 入力の型検査: params は辞書でなければならない。
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")

    # 必須項目の検査: license_name が無いのは入力の不備として扱う。
    if "license_name" not in params:
        raise ValueError("license_name は必須です")

    # 任意項目の取り出し: allowed が無ければ None を渡し、既定の一覧を使わせる。
    license_name = params["license_name"]
    allowed = params.get("allowed")

    # 判定: 純粋関数に任せ、その結果を op の戻り値の形に詰め替える。
    ok, message = check_model_license(license_name, allowed)
    return {"ok": ok, "message": message}
