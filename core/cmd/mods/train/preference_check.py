#!/usr/bin/env python3
# 選好学習の比較データ（prompt・chosen・rejected の 3 つ組）の行を検査する純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 行番号は 0 始まりの位置とする（sibling の bilingual_pair_check と同じ向き）
# 判断: 空文字列と空白だけの文字列は「欠けた項目」とみなす
# 判断: chosen と rejected の一致は文字列の完全一致で判定する（空白の差は別の文章とみなす）
# 判断: 問題の列は行ごとに先頭から並べ、1 行に複数の問題があれば理由を複数返す

# {"責務":{"check_pairs":"比較データの行の列を先頭から読み、3 つ組の形式の問題を行番号と理由の列で返す"},
#  "処理":["rows の各要素を先頭から順に見る","要素が dict でなければ、その行を問題として記録する","prompt・chosen・rejected の各項目が文字列で空でないかを確かめる","chosen と rejected が同じ文字列なら問題として記録する","問題の列を返す（問題が無ければ空の列）"],
#  "引数":{"rows":"dict の列。各 dict は prompt・chosen・rejected の文字列を持つことが期待される"},
#  "戻り値":"問題の列。各要素は {\"row\": 0 始まりの行番号, \"reason\": 理由の文字列} の dict。問題が無ければ空の列",
#  "副作用":"なし",
#  "エラー":["rows が list または tuple でないときは TypeError"],
#  "補足":["rows が空の列のときは問題が無いとみなし、空の列を返す","dict でない要素は、その行の問題として理由を返す（例外にしない）"]}
def check_pairs(rows):
    if not isinstance(rows, (list, tuple)):
        raise TypeError("rows は列（list または tuple）で指定してください")

    problems = []
    for i, row in enumerate(rows):
        # dict でない要素は形式の問題として記録し、次の行へ進む
        if not isinstance(row, dict):
            problems.append({"row": i, "reason": "dict ではありません"})
            continue

        # 必須の項目が文字列で、空でないことを確かめる
        for key in ("prompt", "chosen", "rejected"):
            if key not in row:
                problems.append({"row": i, "reason": key + " がありません"})
            elif not isinstance(row[key], str):
                problems.append({"row": i, "reason": key + " は文字列にしてください"})
            elif row[key].strip() == "":
                problems.append({"row": i, "reason": key + " が空です"})

        # 両方が文字列のときだけ、chosen と rejected が同じかを比べる
        chosen = row.get("chosen")
        rejected = row.get("rejected")
        if (isinstance(chosen, str) and isinstance(rejected, str)
                and chosen.strip() != "" and chosen == rejected):
            problems.append({"row": i, "reason": "chosen と rejected が同じです"})

    return problems
