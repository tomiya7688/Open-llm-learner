# バイト数のリストの合計を、1000 進の単位の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 要素は 0 以上の int（bool は除く）だけを受け付け、int 以外や負の値は型によらず ValueError にする（list 以外だけ TypeError）。空リストは合計 0 として「0B」にする。

from __future__ import annotations

from neo_mem_text import format_bytes


# {"責務":{"total_bytes_text":"バイト数のリストの合計を 1000 進の単位の文字列にする"},"処理":["sizes が list か確かめ、違えば TypeError にする","各要素が 0 以上の int（bool を除く）か確かめ、違えば ValueError にする","要素の合計を求める（空リストは 0）","neo_mem_text.format_bytes で単位付きの文字列にして返す"],"引数":{"sizes":"各要素がバイト数（0 以上の int）のリスト"},"戻り値":{"text":"合計を 1000 進の単位で表した文字列（例: 1.5GB、空リストなら 0B）"},"副作用":"なし","エラー":{"TypeError":"sizes が list でない時","ValueError":"要素に int でないもの・bool・負の値が含まれる時"},"補足":["合計の表記は neo_mem_text.format_bytes に従う"]}
def total_bytes_text(sizes: list) -> str:
    # 型を確かめる
    if not isinstance(sizes, list):
        raise TypeError("sizes は list で指定してください")

    # 各要素がバイト数として正しいか確かめ、合計を求める
    total = 0
    for size in sizes:
        # bool は int の一種だが、量としては不正なので除く
        if isinstance(size, bool) or not isinstance(size, int):
            raise ValueError("sizes の要素は整数で指定してください")
        if size < 0:
            raise ValueError("sizes の要素は 0 以上で指定してください")
        total += size

    # 合計を単位付きの文字列にする（空リストの合計は 0 なので 0B になる）
    return format_bytes(total)
