"""画像の出力ファイル名を重ならないように決める純粋関数 dedupe_image_filename を配信 op として呼べるようにするモジュールです。"""

from image_filename_dedupe import dedupe_image_filename

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_image_filename_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("existing", "base", "ext")


# {"責務": "配信 op の入力 params を検査し、dedupe_image_filename の結果を {\"filename\": 名前} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。existing・base・ext を dedupe_image_filename に渡して結果を包む", "引数": "params: dict。existing（文字列の列）・base（文字列）・ext（文字列）は必須", "戻り値": "dict。{\"filename\": 重ならないファイル名の文字列}", "フィールド": "filename: 決まったファイル名（例: base.ext、base-2.ext）", "副作用": "なし。params と existing は変更しない", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の形・型の誤りは dedupe_image_filename の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。既存の名前との比較は完全一致"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は dedupe_image_filename に任せ、その例外はそのまま伝える
    filename = dedupe_image_filename(
        params["existing"],
        params["base"],
        params["ext"],
    )
    return {"filename": filename}
