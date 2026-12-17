# 判断: 空文字は 0 幅。結合文字は組み合わせず、1 コードポイントごとに W・F・A の規則を当てる（仕様どおりの単純化）。そのため結合用のアクセント記号 U+0301 は曖昧幅 A で 2 幅になる。str 以外は TypeError。
import unicodedata

# 2 幅として数える East Asian Width の区分。W と F は全角、A は曖昧幅（端末によっては全角扱い）。
_WIDE_CLASSES = ("W", "F", "A")


# {"責務": "文字列の表示幅を数える", "処理": "1 文字ずつ east_asian_width を調べ、W・F・A なら 2、それ以外は 1 として合計する", "引数": {"text": "表示幅を数える文字列"}, "戻り値": "表示幅の合計（0 以上の int）", "エラー": {"TypeError": "text が str でない"}}
def display_width(text: str) -> int:
    # 型を先に確認する。bytes を 1 文字ずつ数えてしまうと幅が変わるため
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    total = 0
    for ch in text:
        # 全角・曖昧幅の文字は、端末で 2 つ分の桁を使うため 2 として数える
        # 結合文字も 1 コードポイントとして扱う（組み合わせ後の幅を計算しない単純化）。
        # そのため、結合用のアクセント記号は east_asian_width が A なので 2 として数えられる
        if unicodedata.east_asian_width(ch) in _WIDE_CLASSES:
            total += 2
        else:
            total += 1
    # 空文字は 1 文字も無いので 0 になる
    return total
