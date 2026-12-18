# 判断: 経過秒は 0 以上、閾値は 1 以上の int とする。閾値と同じ経過は「空き時間」とする（以上で判定）。int でない・bool は TypeError、範囲外は ValueError とする。
# {"責務": "最後の操作からの経過時間で空き時間かを判定する", "処理": "elapsed_s が threshold_s 以上なら「空き時間」、未満なら「操作中」を返す", "引数": {"elapsed_s": "最後の操作からの経過（秒）。0 以上の int", "threshold_s": "空き時間とみなす閾値（秒）。1 以上の int"}, "戻り値": "「空き時間」または「操作中」", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "elapsed_s が負、または threshold_s が 1 未満"}}
def neo_idle_detect_check(elapsed_s: int, threshold_s: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(elapsed_s, bool) or not isinstance(elapsed_s, int):
        raise TypeError("elapsed_s は int で指定してください")
    if isinstance(threshold_s, bool) or not isinstance(threshold_s, int):
        raise TypeError("threshold_s は int で指定してください")
    # 値の範囲を確認する
    if elapsed_s < 0:
        raise ValueError("elapsed_s は 0 以上である必要があります")
    if threshold_s < 1:
        raise ValueError("threshold_s は 1 以上である必要があります")
    # 閾値以上なら空き時間とする
    if elapsed_s >= threshold_s:
        return "空き時間"
    return "操作中"
