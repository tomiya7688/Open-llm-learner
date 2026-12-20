#!/usr/bin/env python3
# 対訳データの統計（件数・原文と訳文の平均の長さ・空の組の件数）を返す純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 長さは文字数（len）で数え、前後の空白は取り除かない
# 判断: 空とみなすのは、空白だけの文字列を含む（strip 後に空）の値とする
# 判断: 空の件数は、原文か訳文の少なくとも一方が空の組の数とする（両方空の組も一件に数える）
# 判断: 空の入力（組が 0 件）の平均は 0.0 とする

# {"責務":{"pair_stats":"対訳の組の件数、平均の長さ、空の組の件数を求める"},
#  "処理":["pairs が list または tuple かを確かめる","各組が 2 要素の list または tuple で、要素が文字列かを確かめる","件数を数え、原文と訳文の長さの合計を求める","空の組（片方でも strip 後に空）の件数を数える","件数が 0 のときは平均を 0.0 とし、それ以外は合計を件数で割る"],
#  "引数":{"pairs":"(原文, 訳文) の 2 要素の tuple または list の列。空の列も可"},
#  "戻り値":{"count":"組の件数（整数）","avg_src_len":"原文の文字数の平均（浮動小数点）","avg_tgt_len":"訳文の文字数の平均（浮動小数点）","empty_count":"原文か訳文が空の組の件数（整数）"},
#  "副作用":"なし",
#  "エラー":["pairs が list・tuple でないときは ValueError","組が 2 要素の list・tuple でないときは ValueError","要素が文字列でないときは ValueError"]}
def pair_stats(pairs):
    # 入力の列の形を先に確かめる（不正な入力は ValueError にそろえる）
    if not isinstance(pairs, (list, tuple)):
        raise ValueError("pairs は列（list または tuple）で指定してください")

    count = 0
    src_total = 0
    tgt_total = 0
    empty_count = 0
    for i, pair in enumerate(pairs):
        # 組の形と要素の型を一件ずつ検査する
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("pairs[" + str(i) + "] は 2 要素の組にしてください")
        source, target = pair
        if not isinstance(source, str) or not isinstance(target, str):
            raise ValueError("pairs[" + str(i) + "] の要素は文字列で指定してください")

        count += 1
        src_total += len(source)
        tgt_total += len(target)
        # 片方でも空白だけなら空の組として数える
        if source.strip() == "" or target.strip() == "":
            empty_count += 1

    # 空の入力では平均を 0.0 にし、0 での割り算を避ける
    if count == 0:
        avg_src_len = 0.0
        avg_tgt_len = 0.0
    else:
        avg_src_len = src_total / count
        avg_tgt_len = tgt_total / count

    return {
        "count": count,
        "avg_src_len": avg_src_len,
        "avg_tgt_len": avg_tgt_len,
        "empty_count": empty_count,
    }
