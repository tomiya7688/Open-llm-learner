"""画像入力検査（Issue #36）の操作（assist ops）を登録するモジュールです。

標準ライブラリのみを使い、image_input_check.check_input を呼び出します。
画像の生成やモデルの読み込みは行いません。
"""

from image_input_check import check_input

# 操作が受け取る必須の項目です。
REQUIRED_KEYS = ("prompt", "width", "height", "steps", "cfg")


# {"責務":"画像入力の検査を操作として実行する","処理":["params が dict か確かめる","必須の項目が揃っているか確かめる","check_input で検査して結果を返す"],"引数":{"params":"prompt・width・height・steps・cfg を持つ dict"},"戻り値":"result キーに check_input の結果を入れた dict","エラー":"params が dict でない時に TypeError、必須の項目が無い時に ValueError（日本語）"}
def run_image_input_check(params):
    # 入力が dict でない時は型の誤りとして扱います。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください。")

    # 足りない項目を名前で示し、日本語のメッセージにします。
    missing = [key for key in REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の項目がありません: {', '.join(missing)}")

    # 検査の規則は check_input に任せます。
    result = check_input(
        params["prompt"],
        params["width"],
        params["height"],
        params["steps"],
        params["cfg"],
    )
    return {"result": result}


# 操作名から実行関数への対応です。
# 補足: 呼び出し元はこの辞書だけを見て操作を選びます。
OPS = {"utility_image_input_check": run_image_input_check}
