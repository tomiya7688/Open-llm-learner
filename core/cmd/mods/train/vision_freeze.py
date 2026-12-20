"""VLM/LVM の学習方法（凍結の範囲）を設定から決める純粋な関数。

docs/design/vision-task-heads.md の 4 節に対応する。
線形（linear）、LoRA（lora）、全体の微調整（full）の 3 通りを扱う。
"""

# 対応する学習方法の一覧（順序は設計書の記載順）。
SUPPORTED_MODES = ("linear", "lora", "full")

# 各方法の凍結・学習対象の定義。
# 値は説明文と学習対象の一覧だけを持つ不変の辞書とする。
_MODE_SPECS = {
    "linear": {
        "encoder_frozen": True,
        "trainable": ("head",),
        "description": "エンコーダを凍結し、ヘッドだけを学習する（既定）。",
    },
    "lora": {
        "encoder_frozen": True,
        "trainable": ("lora_adapter", "head"),
        "description": "エンコーダは凍結し、小さな LoRA 層とヘッドを学習する。",
    },
    "full": {
        "encoder_frozen": False,
        "trainable": ("encoder", "head"),
        "description": "エンコーダを含む全体を微調整する（上級者向け、計算資源が要る）。",
    },
}


def build_freeze_plan(mode):
    # 責務: 学習方法の名前から、凍結の範囲と学習対象の説明を返す。
    # 処理: mode を検証し、対応する定義を辞書に詰め直して返す。
    #       trainable は呼び出し側が書き換えられないようタプルのまま渡す。
    # 引数:
    #   mode (str): "linear"、"lora"、"full" のいずれか。
    # 戻り値 (dict):
    #   mode (str): 受け取った学習方法の名前。
    #   encoder_frozen (bool): エンコーダを凍結するなら True。
    #   trainable (tuple[str, ...]): 学習対象の名前の一覧。
    #   description (str): 日本語の説明文。
    # フィールド: 上記の戻り値の各キー。
    # 副作用: なし。
    # エラー: mode が文字列でない、または未知の値なら ValueError。
    # 補足: 凍結の範囲はこの関数だけで決め、trainer.py 側では参照のみとする。
    if not isinstance(mode, str) or mode not in _MODE_SPECS:
        raise ValueError(
            "未知の学習方法です: {!r}（指定可能: {}）".format(mode, ", ".join(SUPPORTED_MODES))
        )
    spec = _MODE_SPECS[mode]
    return {
        "mode": mode,
        "encoder_frozen": spec["encoder_frozen"],
        "trainable": tuple(spec["trainable"]),
        "description": spec["description"],
    }
