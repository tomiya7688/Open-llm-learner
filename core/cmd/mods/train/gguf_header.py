# GGUF ファイル先頭のヘッダ（マジック・版・件数）を検査する純粋関数（Issue #62）
# バイト列だけを受け取り、ファイルの読込・テンソルの読込・llama.cpp の実行は行わない
import struct

MAGIC = b"GGUF"
HEADER_SIZE = 24
SUPPORTED_VERSIONS = (2, 3)
MAX_COUNT = 1_000_000


# {"責務":"GGUF のヘッダ 24 バイトを検査し、結果を dict で返す","処理":["data が bytes でなければ ValueError にする","先頭 4 バイトのマジックを照合する","版（uint32 LE）が 2 か 3 かを確かめる","テンソル件数と metadata 件数（uint64 LE）を読み、範囲を確かめる","長さが 24 バイト未満なら問題として記録し、読めなかった件数は 0 にする"],"引数":{"data":"GGUF ファイルの先頭部分のバイト列（bytes）"},"戻り値":"{\"magic_ok\": bool, \"version\": int, \"tensor_count\": int, \"metadata_count\": int, \"problems\": [問題の説明（日本語）]}","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"data が bytes でない時は ValueError（日本語）。形式の問題は例外にせず problems に入れる"}
def check_header(data: bytes) -> dict:
    # 入力の型を先に確かめる。bytes 以外は形式の問題ではなく呼び出しの誤りなので例外にする
    if not isinstance(data, bytes):
        raise ValueError("data は bytes にしてください")
    # 問題の一覧と、読めた値を集める
    problems = []
    # 長さが足りない時は、読めない項目を 0 のままにして問題を残す
    if len(data) < HEADER_SIZE:
        problems.append(f"ヘッダが {HEADER_SIZE} バイト未満です（{len(data)} バイト）")
    # マジックは先頭 4 バイトが読めれば照合する
    magic_ok = data[:4] == MAGIC
    if len(data) >= 4 and not magic_ok:
        problems.append("マジックが GGUF ではありません")
    # 版は 4 バイト目から 4 バイト（uint32 LE）を読む
    version = 0
    if len(data) >= 8:
        version = struct.unpack_from("<I", data, 4)[0]
        if version not in SUPPORTED_VERSIONS:
            problems.append(f"未対応の版です: {version}（対応は 2 か 3）")
    # 件数は 24 バイトそろった時だけ読む。読めない時は 0 のまま
    tensor_count = 0
    metadata_count = 0
    if len(data) >= HEADER_SIZE:
        tensor_count = struct.unpack_from("<Q", data, 8)[0]
        metadata_count = struct.unpack_from("<Q", data, 16)[0]
        problems.extend(_count_problems("テンソル件数", tensor_count))
        problems.extend(_count_problems("metadata 件数", metadata_count))
    return {
        "magic_ok": magic_ok,
        "version": version,
        "tensor_count": tensor_count,
        "metadata_count": metadata_count,
        "problems": problems,
    }


# {"責務":"件数が 0 以上 1000000 以下かを確かめ、外れた時の問題文を返す","処理":["件数が 0 未満なら問題にする","件数が上限を超えたら問題にする"],"引数":{"label":"件数の名前（日本語）","count":"読んだ件数（int）"},"戻り値":"問題文の list（問題が無ければ空の list）","副作用":{"ファイル":"なし"},"エラー":"なし"}
def _count_problems(label: str, count: int) -> list:
    # 負の件数は uint64 では起きないが、規格の条件として確かめる
    if count < 0:
        return [f"{label}が負の値です: {count}"]
    # 上限を超える件数は、巨大な確保を避けるために問題にする
    if count > MAX_COUNT:
        return [f"{label}が上限 {MAX_COUNT} を超えています: {count}"]
    return []
