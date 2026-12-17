# 卓球のサーブの側を求める（U5510）。合計の得点から、次にサーブする側（先攻 0、後攻 1）を返す。
# 外部への通信・保存は行わない。純粋な関数。
# 判断: 得点は 0〜60 の整数とする（設計書の範囲）。戻り値は整数 0 か 1。
# {"責務":{"module":"合計の得点から次にサーブする側（先攻 0、後攻 1）を求める"},
#  "処理":["_check_score: 得点が整数で範囲の中か確かめる","pingpong_server_side: 得点 n が 20 未満なら (n ÷ 2 の商) を 2 で割った余り、20 以上なら (n − 20) を 2 で割った余りを返す"],
#  "補足":"式は設計書（U5510）の通りに実装する。"}

# 判断: 得点の範囲は 0〜60（設計書の範囲）
_SCORE_MIN = 0
_SCORE_MAX = 60
# この得点から、式を切り替える
_SWITCH_SCORE = 20


# {"責務":{"_check_score":"得点が整数で、0〜60 の範囲に入っているかを確かめる"},
#  "処理":["bool を除く整数であるか確かめる","範囲の外なら拒否する"],
#  "引数":{"score":"合計の得点"},
#  "戻り値":{"score":"確かめた得点（整数）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_score(score):
    # bool は int の一種だが、真偽値を得点として受け取らない
    if isinstance(score, bool) or not isinstance(score, int):
        raise ValueError("得点は整数で指定してください")
    if score < _SCORE_MIN or score > _SCORE_MAX:
        raise ValueError(f"得点は {_SCORE_MIN} 以上 {_SCORE_MAX} 以下で指定してください")
    return score


# {"責務":{"pingpong_server_side":"合計の得点から次にサーブする側（先攻 0、後攻 1）を求める"},
#  "処理":["得点を範囲の中で確かめる","20 未満なら (n ÷ 2 の商) を 2 で割った余りを求める","20 以上なら (n − 20) を 2 で割った余りを求める"],
#  "引数":{"score":"合計の得点（整数、0〜60）"},
#  "戻り値":{"side":"サーブする側（先攻は 0、後攻は 1 の整数）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def pingpong_server_side(score):
    score = _check_score(score)
    if score < _SWITCH_SCORE:
        # 20 点未満は、2 点ごとに側が替わる
        return (score // 2) % 2
    # 20 点以上は、20 点を基準に 1 点ごとに側が替わる
    return (score - _SWITCH_SCORE) % 2
