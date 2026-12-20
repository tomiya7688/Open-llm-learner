"""資源交換契約の検査関数 check_resource_contract を配信 op として呼べるようにするモジュールです。"""

from resource_contract import check_resource_contract

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_resource_contract_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("max_time_s", "max_ram_gb", "max_vram_gb", "target_accuracy")


# {"責務": "配信 op の入力 params を検査し、check_resource_contract の問題の説明文の一覧を {\"problems\": [...]} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。必須キーを取り出して check_resource_contract に渡し、結果を包む", "引数": "params: dict。max_time_s（数値）・max_ram_gb（数値）・max_vram_gb（数値）・target_accuracy（数値）は必須で、他のキーは無視する", "戻り値": "dict。{\"problems\": [...]}（問題の日本語説明文の list[str]。問題が無ければ空の list）", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型の誤りは check_resource_contract の TypeError をそのまま伝える", "補足": "値の範囲外は例外にせず problems に入れて返す。例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は check_resource_contract に任せ、その例外はそのまま伝える
    problems = check_resource_contract(
        params["max_time_s"],
        params["max_ram_gb"],
        params["max_vram_gb"],
        params["target_accuracy"],
    )
    return {"problems": problems}
