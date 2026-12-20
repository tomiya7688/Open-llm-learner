"""点検レポートの作成関数 build_check_report を配信 op として呼べるようにするモジュールです。"""

from check_report import build_check_report

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_check_report_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("bad_text", "length_hist")


# {"責務": "配信 op の入力 params を検査し、build_check_report の結果を {\"report\": 文字列} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。bad_text と length_hist を build_check_report に渡し、結果の文字列を包む", "引数": "params: dict。bad_text（list）・length_hist（dict）は必須", "戻り値": "dict。{\"report\": 見出し付きの日本語の点検レポート（str）}", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型の誤りは build_check_report の TypeError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない。ファイルへの書き出しは行わない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 型の検査は build_check_report に任せ、その例外はそのまま伝える
    report = build_check_report(params["bad_text"], params["length_hist"])
    return {"report": report}
