# 投機的デコーディングの「下書き→検証」の 1 回分について、却下数・採択率・残す数を計算する純粋な関数。標準ライブラリのみ。ファイル I/O やネットワークは使わない。
# 判断: 採択率は accepted / draft_len を小数第 4 位で四捨五入する
# 判断: keep は採択された数と同じにする（採択分だけ残す方針）
# 判断: bool は整数として扱わない（True を 1 とみなさない）


# {"責務":{"plan_draft_verify":"下書きの長さと採択数から、却下数・採択率・残す数を計算する"},
#  "処理":["draft_len と accepted が int（bool を除く）か確かめる","draft_len が 1 以上か確かめる","accepted が 0 以上 draft_len 以下か確かめる","却下数を draft_len − accepted で求める","採択率を accepted / draft_len で求め、小数第 4 位で四捨五入する","残す数を採択数と同じにして、結果の辞書を作る"],
#  "引数":{"draft_len":"下書きのトークン数（1 以上）","accepted":"検証で採択されたトークン数（0 以上 draft_len 以下）"},
#  "戻り値":{"draft_len":"入力の下書きの長さ","accepted":"入力の採択数","rejected":"却下数（draft_len − accepted）","rate":"採択率（小数第 4 位で四捨五入）","keep":"残す数（accepted と同じ）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"draft_len または accepted が int でない時（bool を含む）","ValueError":"draft_len が 1 未満、または accepted が 0 未満か draft_len を超える時"},
#  "補足":["戻り値の rate は float で返す"]}
def plan_draft_verify(draft_len, accepted):
    # 型を先に確かめ、数の範囲の判定で型違いの値を扱わないようにする
    if isinstance(draft_len, bool) or not isinstance(draft_len, int):
        raise TypeError("draft_len は int で指定してください")
    if isinstance(accepted, bool) or not isinstance(accepted, int):
        raise TypeError("accepted は int で指定してください")

    # 下書きが 0 個では採択率が決まらないため止める
    if draft_len < 1:
        raise ValueError("draft_len は 1 以上にしてください")
    # 採択数は 0 から下書きの長さまでの範囲に限る
    if accepted < 0 or accepted > draft_len:
        raise ValueError("accepted は 0 以上 draft_len 以下にしてください")

    # 却下された分は下書きから採択分を引いた数
    rejected = draft_len - accepted
    # 採択率は小数第 4 位で丸め、報告の表示を揃える
    rate = round(accepted / draft_len, 4)
    # 採択分だけを残す
    keep = accepted

    return {
        "draft_len": draft_len,
        "accepted": accepted,
        "rejected": rejected,
        "rate": float(rate),
        "keep": keep,
    }
