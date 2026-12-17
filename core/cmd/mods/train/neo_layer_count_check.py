# 判断: 層の並び文字列は長さ 1〜64、文字は M・W・G・A のみ（小文字は不可）、最後の文字は G か A とする。空文字は長さの問題だけを報告し、最後の文字の検査は行わない。
"""層の並び文字列（例: MWGA）の形式を検査するモジュール。外部接続・ファイル書き込み・GUI は行わない。"""

# 使ってよい文字の集合
ALLOWED_CHARS = frozenset("MWGA")

# 最後に置いてよい文字の集合
ALLOWED_LAST_CHARS = frozenset("GA")

# 長さの下限と上限
MIN_LENGTH = 1
MAX_LENGTH = 64


# {"責務": "層の並び文字列が仕様に合うかを検査する", "処理": "型を検査したあと、長さ、使用文字、最後の文字の順に問題を集め、問題が無ければ ok を true にする", "引数": "layers: 層の並び文字列（str）", "戻り値": "キー ok（bool）と problems（問題文の list）を持つ dict", "エラー": "layers が str でない場合は TypeError。仕様違反は例外にせず problems に入れる"}
def check_layers(layers: str) -> dict:
    # bool や数値などの非 str は検査できないので拒否する
    if not isinstance(layers, str):
        raise TypeError("layers は str で指定してください")

    problems = []
    length = len(layers)

    # 長さが 1〜64 の範囲にあるかを確かめる
    if length < MIN_LENGTH or length > MAX_LENGTH:
        problems.append(f"長さが {MIN_LENGTH}〜{MAX_LENGTH} の範囲外です: {length}")

    # 使えない文字を重複なしで集めて報告する
    bad_chars = sorted({ch for ch in layers if ch not in ALLOWED_CHARS})
    if bad_chars:
        problems.append("使えない文字があります: " + "".join(bad_chars))

    # 空文字では最後の文字が存在しないので、この検査を飛ばす
    if length >= MIN_LENGTH and layers[-1] not in ALLOWED_LAST_CHARS:
        problems.append("最後の文字は G か A にしてください")

    return {"ok": len(problems) == 0, "problems": problems}
