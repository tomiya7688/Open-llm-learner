# 判断: 前後の空白は除去せずそのまま検査する（空白が混じれば不正）。大文字の 16 進数字は不正として problems に理由を入れる。空文字列は長さの問題として扱う。
# SHA-256 の 16 進表記の長さ（64 文字）
SHA256_HEX_LENGTH = 64
# 許可する小文字の 16 進数字。str.isdigit などは全角数字も通すため、文字を明示的に並べる
HEX_LOWER = "0123456789abcdef"
# 大文字の 16 進数字。これらは形式としては近いが、比較に使う表記と揃わないため別に扱う
HEX_UPPER = "ABCDEF"


# {"責務": "文字列が SHA-256 の小文字 16 進表記（64 文字）かを検査する", "処理": "長さを確認し、大文字の 16 進数字と、16 進数以外の文字を別々に問題として集める", "引数": {"digest": "検査する文字列"}, "戻り値": "{ok: bool, problems: list of str} の辞書", "エラー": {"TypeError": "digest が str でない"}}
def sha256_format_check(digest: str) -> dict:
    # 型を先に確認する。bytes などを受け取ると長さの判定が意味を失うため拒否する
    if not isinstance(digest, str):
        raise TypeError("digest は str で指定してください")
    problems = []
    # 長さが違う時は、理由として実際の長さを入れる（何文字足りないかを利用者が判断できるように）
    if len(digest) != SHA256_HEX_LENGTH:
        problems.append(f"長さが {SHA256_HEX_LENGTH} 文字ではありません（実際 {len(digest)} 文字）")
    # 大文字は一文字でも含めば問題にする。比較は小文字で行うため、大文字のままでは一致しないことがあるから
    if any(ch in HEX_UPPER for ch in digest):
        problems.append("大文字の 16 進数字が含まれています。小文字に統一してください")
    # 16 進数以外の文字（空白や記号など）が一つでもあれば問題にする
    if any(ch not in HEX_LOWER and ch not in HEX_UPPER for ch in digest):
        problems.append("16 進数（0-9, a-f）以外の文字が含まれています")
    # 問題が 1 つも無い時だけ ok にする
    return {"ok": not problems, "problems": problems}
