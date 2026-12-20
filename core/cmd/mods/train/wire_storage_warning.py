"""storage_space_warning の公開関数 storage_space_warning を配信 op として呼べるようにするモジュールです。"""

from storage_space_warning import storage_space_warning

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_storage_warning_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("free_bytes", "needed_bytes")


# {"責務": "配信 op の入力 params を検査し、storage_space_warning の結果を {\"warning\": 文字列または None} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。margin が省略されていれば既定の 0.1 を使い、storage_space_warning に渡して結果を包む", "引数": "params: dict。free_bytes（int）・needed_bytes（int）は必須、margin（float）は省略可（既定 0.1）", "戻り値": "dict。{\"warning\": str}（足りない場合の警告文）または {\"warning\": None}（足りている場合）", "フィールド": "warning: 警告文の str、または None", "副作用": "なし。ファイルには触れず、params も変更しない", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・範囲の誤りは storage_space_warning の ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。判定の式は storage_space_warning に任せる"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # margin は省略可。省略時は公開関数の既定値 0.1 に任せる
    kwargs = {}
    if "margin" in params:
        kwargs["margin"] = params["margin"]

    # 検査と判定は公開関数に任せ、その例外はそのまま伝える
    warning = storage_space_warning(
        params["free_bytes"],
        params["needed_bytes"],
        **kwargs,
    )
    return {"warning": warning}
