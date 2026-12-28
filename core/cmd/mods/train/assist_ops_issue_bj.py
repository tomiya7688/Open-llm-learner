# GGUF ヘッダ検査を学習画面の操作として包む薄い層（Issue #62）
# 操作は dict で受けて dict で返す。ファイルの読込・学習・通信は行わない
import gguf_header


# {"責務":"16 進文字列の GGUF 先頭バイト列からヘッダを検査し、結果を dict で返す","処理":["params が dict でなければ TypeError にする","data_hex の欠落を ValueError にする","data_hex を bytes に変換し、不正な 16 進を ValueError にする","gguf_header.check_header で検査する"],"引数":{"params":"{\"data_hex\": GGUF 先頭の 16 進文字列}"},"戻り値":"{\"header\": check_header の結果 dict}","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"params が dict でなければ TypeError。data_hex の欠落・文字列でない値・16 進の誤りは ValueError（日本語）。ヘッダの形式の問題は problems に入り例外にしない"}
def run_gguf_header(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 16 進文字列が無ければ検査できない
    if "data_hex" not in params:
        raise ValueError("'data_hex' がありません")
    text = params["data_hex"]
    if not isinstance(text, str):
        raise ValueError("'data_hex' は文字列にしてください")
    # 16 進として読めない時は、利用者に分かる言葉で伝える
    try:
        data = bytes.fromhex(text)
    except ValueError:
        raise ValueError("'data_hex' が 16 進文字列ではありません")
    return {"header": gguf_header.check_header(data)}


# 操作名と実行関数の対応。学習画面の操作一覧はこの辞書を参照する
OPS = {"utility_gguf_header": run_gguf_header}
