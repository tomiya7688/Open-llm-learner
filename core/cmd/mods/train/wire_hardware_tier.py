"""ハードウェア区分の純粋関数 classify_hardware を配信 op として呼べるようにするモジュールです。"""

from hardware_tier import classify_hardware

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_hardware_tier_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("vram_gb", "ram_gb", "has_gpu")


# {"責務": "配信 op の入力 params を検査し、classify_hardware の結果を {\"tier\": 区分名} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。足りた引数を classify_hardware に渡し、返った区分名を包む", "引数": "params: dict。vram_gb（数値）・ram_gb（数値）・has_gpu（bool）は必須", "戻り値": "dict。{\"tier\": 区分名}（storage_only・cpu_only・low_ram・workstation・gaming のいずれか）", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・範囲の誤りは classify_hardware の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない。副作用はない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は classify_hardware に任せ、その例外はそのまま伝える
    tier = classify_hardware(
        params["vram_gb"],
        params["ram_gb"],
        params["has_gpu"],
    )
    return {"tier": tier}
