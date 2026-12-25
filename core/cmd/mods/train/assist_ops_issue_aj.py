"""Issue #96 の操作を束ねる補助モジュールです。

手法の推薦（method_recommend）を、操作名から呼び出せる形で公開します。
"""

from method_recommend import recommend

# 必要な入力キーの一覧です。
_REQUIRED_KEYS = ("purpose", "vram_mb", "ram_mb")


# {"責務":"手法推薦の操作を実行する","処理":["入力が辞書か確認する","必要なキーが揃っているか確認する","recommend を呼んで候補を返す"],"引数":{"params":"purpose・vram_mb・ram_mb を含む辞書"},"戻り値":"candidates キーに候補リストを持つ辞書","エラー":"辞書でなければ TypeError、キーが不足すれば ValueError"}
def run_method_recommend(params):
    # 入力は辞書で受け取る必要がある
    if not isinstance(params, dict):
        raise TypeError("params は辞書で指定してください。")
    # 不足しているキーを一覧にして、利用者が直せるように伝える
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("必要な項目がありません: " + ", ".join(missing))
    candidates = recommend(params["purpose"], params["vram_mb"], params["ram_mb"])
    return {"candidates": candidates}


# 操作名から実行関数への対応表です。
OPS = {"utility_method_recommend": run_method_recommend}
