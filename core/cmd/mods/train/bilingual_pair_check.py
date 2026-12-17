#!/usr/bin/env python3
# 対訳の列で、原文と訳文の片方だけが空の組を列挙する純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 空とみなすのは空白だけの文字列を含む（strip 後に空）とする
# 判断: 両方が空の組は対象外とする（片方だけが空の組のみ列挙する）
# 判断: 列挙する値は 0 始まりの組の位置とする
# 判断: 個々の組の中の空文字列は、列挙の対象になるための値であり、ValueError にはしない（ValueError は pairs 全体が空のときだけ）

# {"責務":{"bilingual_pair_check":"対訳の組を先頭から読み、片方だけが空の組の位置を列挙する"},
#  "処理":["pairs が列か、空でないかを確かめる","各組が 2 要素で、要素が文字列かを確かめる","原文と訳文の片方だけが空の組の位置を集める","列挙が空なら ok を真とする"],
#  "引数":{"pairs":"(原文, 訳文) の 2 要素のタプルまたはリストの列"},
#  "戻り値":{"ok":"片方だけ空の組が無ければ真","mismatched":"片方だけ空の組の 0 始まりの位置の列"},
#  "副作用":"なし",
#  "エラー":["pairs が列（list または tuple）でないときは TypeError","要素が文字列でないときは TypeError","pairs が空の列のときは ValueError","組が 2 要素でないときは ValueError"],
#  "補足":["両方が空の組は一致とみなし、列挙しない"]}
def bilingual_pair_check(pairs):
    if not isinstance(pairs, (list, tuple)):
        raise TypeError("pairs は列（list または tuple）で指定してください")
    if len(pairs) == 0:
        raise ValueError("pairs は空の列にできません")

    mismatched = []
    for i, pair in enumerate(pairs):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("pairs[" + str(i) + "] は 2 要素の組にしてください")
        source, target = pair
        if not isinstance(source, str) or not isinstance(target, str):
            raise TypeError("pairs[" + str(i) + "] の要素は文字列で指定してください")

        # 空白だけの文字列も空とみなし、片方だけが空の組を記録する
        if (source.strip() == "") != (target.strip() == ""):
            mismatched.append(i)

    return {"ok": not mismatched, "mismatched": mismatched}
