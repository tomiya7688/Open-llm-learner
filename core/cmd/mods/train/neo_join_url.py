# 基底の URL と経路を、スラッシュを一つずつ整えて連結する純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 基底は小文字の http:// か https:// で始まり、その後に 1 文字以上が必要（違えば ValueError）。経路の先頭と基底の末尾の / は一つだけ取り除き、取り除いた後の経路が空なら基底をそのまま返す。

from __future__ import annotations


# 受け付ける URL の接頭辞
ALLOWED_SCHEMES = ("http://", "https://")


# {"責務":{"join_url":"基底の URL と経路を、境界の / を一つずつ整えて連結する"},"処理":["base と path が str か確かめ、違えば TypeError にする","base が http:// か https:// で始まり、その後に文字があるか確かめ、違えば ValueError にする","base の末尾の / を一つ、path の先頭の / を一つ取り除く","path が空なら base をそのまま返す","空でなければ『base/path』で連結して返す"],"引数":{"base":"基底の URL（http:// か https:// で始まる文字列）","path":"基底に続ける経路（空でもよい）"},"戻り値":{"url":"連結した URL の文字列"},"副作用":"なし","エラー":{"TypeError":"base または path が str でない時","ValueError":"base が http:// か https:// で始まらない時、または接頭辞の後が空の時"},"補足":["例: ('https://a.example/', '/v1/models') は 'https://a.example/v1/models' になる"]}
def join_url(base: str, path: str) -> str:
    # 型を確かめる
    if not isinstance(base, str):
        raise TypeError("base は str で指定してください")
    if not isinstance(path, str):
        raise TypeError("path は str で指定してください")

    # 基底が http:// か https:// で始まり、その後に文字があるか確かめる
    prefix = next((s for s in ALLOWED_SCHEMES if base.startswith(s)), None)
    if prefix is None:
        raise ValueError("base は http:// か https:// で始まる URL で指定してください")
    if base[len(prefix):] == "":
        raise ValueError("base は接頭辞の後に文字がある URL で指定してください")

    # 基底の末尾の / を一つ、経路の先頭の / を一つ取り除く
    head = base[:-1] if base.endswith("/") else base
    tail = path[1:] if path.startswith("/") else path

    # 取り除いた後の経路が空なら基底のみを返す
    if tail == "":
        return base

    # 境界に / を一つだけ入れて連結する
    return head + "/" + tail
