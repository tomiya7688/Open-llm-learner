# 易しい順の学習の段階ごとの文書数を割り振る純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 端数（num_docs を stages で割った余り）は前の段階から 1 件ずつ足す（前の段階ほど多くなり、段階の差は最大 1 件）
# 判断: stages は num_docs 以下とし、どの段階も 0 件にならないようにする

import itertools


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"stage_sizes":"文書数を段階数に分け、段階ごとの文書数と累計の表を作る"},
#  "処理":["num_docs と stages が整数か確かめる","num_docs が 1 以上、stages が 1 以上 num_docs 以下か確かめる","num_docs を stages で割り、商を各段階の基本数にする","余りの件数を、前の段階から 1 件ずつ足す","段階ごとの件数と、その累計を返す"],
#  "引数":{"num_docs":"文書の総数（1 以上の整数）","stages":"段階の数（1 以上 num_docs 以下の整数）"},
#  "戻り値":{"sizes":"段階ごとの文書数の一覧（合計は num_docs）","cumulative":"段階ごとの累計の一覧（最後の要素は num_docs）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"num_docs か stages が整数でない時（bool を含む）","ValueError":"num_docs が 1 未満の時、stages が 1 未満または num_docs を超える時"},
#  "補足":["stages が 1 の時は全件が 1 段階に入る","num_docs と stages が同じ時は、全段階が 1 件ずつになる"]}
def stage_sizes(num_docs, stages):
    if not _is_int(num_docs):
        raise TypeError("num_docs は整数で指定してください")
    if not _is_int(stages):
        raise TypeError("stages は整数で指定してください")
    if num_docs < 1:
        raise ValueError("num_docs は 1 以上で指定してください")
    if stages < 1:
        raise ValueError("stages は 1 以上で指定してください")
    if stages > num_docs:
        raise ValueError("stages は num_docs 以下で指定してください（空の段階を作らないため）")

    # 基本数と余りに分け、余りは前の段階から 1 件ずつ足す
    base, remainder = divmod(num_docs, stages)
    sizes = [base + (1 if i < remainder else 0) for i in range(stages)]
    cumulative = list(itertools.accumulate(sizes))
    return {"sizes": sizes, "cumulative": cumulative}
