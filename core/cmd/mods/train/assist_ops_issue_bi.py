"""Safetensors ヘッダ検査の操作（assist ops）を登録するモジュールです。

標準ライブラリのみを使い、safetensors_header.parse_header を呼び出します。
ファイルの読み込みや書き込みは行いません。呼び出し元が 16 進数の文字列でバイト列を渡します。
"""

from safetensors_header import parse_header


# {"責務":"16 進数のバイト列から Safetensors のヘッダを検査する操作を実行する","処理":["paramsがdictか確認する","data_hexの有無と文字列であることを確認する","16進数をバイト列に変える","parse_headerでヘッダを検査する"],"引数":{"params":"data_hex（16進数の文字列）を持つdict"},"戻り値":"headerキーに検査結果のdictを入れたdict","エラー":"paramsがdictでない時にTypeError、data_hexが無い・文字列でない・16進数として誤っている時やヘッダが誤っている時にValueError（日本語）"}
def run_safetensors_header(params):
    # 入力が dict でなければ、型の誤りとして扱います。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください。")

    # 必要な項目が無ければ、日本語で示します。
    if "data_hex" not in params:
        raise ValueError("必須の項目がありません: data_hex")

    # 16 進数は文字列で渡す必要があります。
    data_hex = params["data_hex"]
    if not isinstance(data_hex, str):
        raise ValueError("data_hex は 16 進数の文字列で指定してください。")

    # 16 進数として読めない時は、日本語のエラーに変えます。
    try:
        data = bytes.fromhex(data_hex)
    except ValueError:
        raise ValueError("data_hex を 16 進数として読めません。")

    # ヘッダの検査は parse_header に任せます。
    return {"header": parse_header(data)}


# 操作名から実行関数への対応です。
# 補足: 呼び出し元はこの辞書だけを見て操作を選びます。
OPS = {"utility_safetensors_header": run_safetensors_header}
