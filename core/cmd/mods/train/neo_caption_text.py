# 判断: 空白は Python の \s（改行・タブを含む）を 1 つの半角スペースに置き換える。空白だけの入力は空文字を返す。200 文字ちょうどは省略せず、201 文字以上は先頭 199 文字に「…」を付けて計 200 文字にする。str 以外は TypeError。
import re

MAX_LEN = 200
ELLIPSIS = "…"


# {"責務": "キャプションを表示用に整える", "処理": "前後の空白を除き、連続する空白を 1 つにまとめ、200 文字を超える場合は先頭 199 文字に「…」を付けて 200 文字にする", "引数": {"caption": "元のキャプション文字列"}, "戻り値": "整形後の str（最大 200 文字）", "エラー": {"TypeError": "caption が str でない"}}
def caption_text(caption: str) -> str:
    # 型を先に確認する（None を空文字扱いにすると入力漏れを隠してしまうため）
    if not isinstance(caption, str):
        raise TypeError("caption は str で指定してください")
    # 連続する空白（改行・タブを含む）を 1 つの半角スペースにまとめ、前後の空白を除く
    collapsed = re.sub(r"\s+", " ", caption).strip()
    # 200 文字以下はそのまま返す（ちょうど 200 文字は省略しない）
    if len(collapsed) <= MAX_LEN:
        return collapsed
    # 「…」も 1 文字として数え、合計が 200 文字になるように先頭 199 文字を残す
    return collapsed[: MAX_LEN - 1] + ELLIPSIS
