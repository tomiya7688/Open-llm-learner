"""文字列の構造化形式を判定する純粋関数 detect_structured_format を配信 op として呼べるようにするモジュールです。"""

import detect_structured_format

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_detect_structured_format_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("text",)


# {"責務": "配信 op の入力 params を検査し、detect_structured_format の結果を {\"format\": 判定結果} で返す", "処理": "params が dict か確かめ、必須キー text の有無を見る。text を detect_structured_format に渡し、結果を包む", "引数": "params: dict。text（str）は必須", "戻り値": "dict。{\"format\": 形式と理由を持つ dict}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でなければ TypeError。text が無ければ ValueError。text が文字列でなければ detect_structured_format の ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 判定は detect_structured_format に任せ、その例外はそのまま伝える
    result = detect_structured_format.detect_structured_format(params["text"])
    return {"format": result}
