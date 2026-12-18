# 判断: 純粋関数。副作用なし。


# {"責務":"評価の件数を表示文字列にする","処理":"件数が 0 なら「評価なし」、1 以上なら「評価 N 件」を返す","引数":"count 評価の件数の int。0 以上","戻り値":"str 「評価なし」または「評価 N 件」","エラー":"型が int でなければ TypeError。0 未満は ValueError"}
def neo_eval_sample_count_text(count):
    # 型は int だけを受け付ける。bool は int の派生だが拒否する。
    if type(count) is not int:
        raise TypeError("count は int が必要です")
    # 件数は 0 以上だけを受け付ける。
    if count < 0:
        raise ValueError(f"件数は 0 以上が必要です: {count}")
    # 0 件のときは「評価なし」と表示する。
    if count == 0:
        return "評価なし"
    return f"評価 {count} 件"
