# 判断: 純粋関数。副作用なし。
# 評価にかかった時間（秒）が 0 以上 86400 以下かを検査する。外部への通信・保存は行わない。

# 評価時間の下限と上限（秒。86400 は 1 日）
_MIN_SECONDS = 0.0
_MAX_SECONDS = 86400.0


# {"責務":"評価にかかった時間（秒）が 0 以上 86400 以下かを検査する","処理":"型を確かめ、範囲内なら ok、範囲外（NaN を含む）なら理由を problems に入れる","引数":"seconds: float（評価にかかった秒数）","戻り値":"{ok: bool, problems: [str]} の辞書","エラー":"型が違う時（bool と int を含む）は TypeError"}
def neo_eval_seconds_check(seconds):
    # bool と int は秒数として扱わず、float だけを受け付ける
    if isinstance(seconds, bool) or not isinstance(seconds, float):
        raise TypeError("seconds は float で指定してください")
    # NaN は比較が偽になるので、範囲外として問題に入れる
    if _MIN_SECONDS <= seconds <= _MAX_SECONDS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["評価時間が 0 以上 86400 以下の範囲外"]}
