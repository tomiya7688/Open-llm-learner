# 判断: チェックサムは 64 文字の 16 進のみを受け付け、大文字は小文字に揃えてから先頭 8 文字を使う。形式違いは値の問題として ValueError、型違い（bool を含む）は TypeError とする。
import re


_SHA256_HEX = re.compile(r"[0-9a-fA-F]{64}")


# {"責務": "sha256 チェックサムを表示用の短い形にする", "処理": "64 文字の 16 進かを確かめ、小文字にして先頭 8 文字と「…」を組み立てる", "引数": {"checksum": "64 文字の 16 進文字列"}, "戻り値": "「sha256 a1b2c3d4…」の形の文字列", "エラー": {"TypeError": "checksum が str でない（bool を含む）", "ValueError": "64 文字の 16 進でない"}}
def neo_checksum_short_text(checksum: str) -> str:
    # 型を先に確認する（str 以外は受け付けない）
    if isinstance(checksum, bool) or not isinstance(checksum, str):
        raise TypeError("checksum は str で指定してください")
    # 形式（64 文字の 16 進）を確認する
    if not _SHA256_HEX.fullmatch(checksum):
        raise ValueError("checksum は 64 文字の 16 進である必要があります")
    # 表示用に小文字へ揃えて先頭 8 文字だけを使う
    return f"sha256 {checksum[:8].lower()}…"
