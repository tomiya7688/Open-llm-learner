# 判断: 未指定（None）・bool・int 以外は TypeError。範囲（1〜1048576）外の値は ValueError にせず problems に入れる。範囲内で 2 のべき乗でない時だけ note を付ける。
from typing import Dict, List

SEQ_LEN_MIN = 1
SEQ_LEN_MAX = 1048576


# {"責務": "系列長が1〜1048576の範囲にあるかと2のべき乗かを検査する", "処理": "bool と非 int を TypeError にし、範囲外は problems に記録し、範囲内で2のべき乗でない時だけ note を付けて結果を返す", "引数": {"seq_len": "系列長。int で、1〜1048576 が有効範囲"}, "戻り値": "ok と problems を持つ dict。範囲内で2のべき乗でない時は note も持つ", "エラー": {"TypeError": "seq_len が int でない、または bool"}}
def check_seq_len(seq_len: int) -> Dict[str, object]:
    # 型を先に確認する（bool は int の一種だが、系列長としては扱わない）
    if isinstance(seq_len, bool) or not isinstance(seq_len, int):
        raise TypeError("seq_len は int で指定してください")
    # 範囲外は検査結果の問題として記録する
    problems: List[str] = _range_problems(seq_len)
    result: Dict[str, object] = {"ok": not problems, "problems": problems}
    # 範囲内で 2 のべき乗でない時だけ note を付ける（1 は 2 の 0 乗なので対象外）
    if not problems and not _is_power_of_two(seq_len):
        result["note"] = f"系列長 {seq_len} は 2 のべき乗ではありません"
    return result


# {"責務": "系列長の範囲外の問題を文字列のリストにする", "処理": "下限未満と上限超過をそれぞれ判定し、該当する説明文を順に並べる", "引数": {"seq_len": "検査する系列長（int）"}, "戻り値": "問題の説明文のリスト。範囲内なら空リスト", "エラー": {"TypeError": "なし（呼び出し元で型を確認済みの前提）", "ValueError": "なし"}}
def _range_problems(seq_len: int) -> List[str]:
    # 問題の説明文を入れるリスト
    found: List[str] = []
    # 下限を下回る値は 1 以上を求める文にする
    if seq_len < SEQ_LEN_MIN:
        found.append(f"系列長 {seq_len} は {SEQ_LEN_MIN} 以上である必要があります")
    # 上限を超える値は 1048576 以下を求める文にする
    if seq_len > SEQ_LEN_MAX:
        found.append(f"系列長 {seq_len} は {SEQ_LEN_MAX} 以下である必要があります")
    return found


# {"責務": "正の整数が2のべき乗かを判定する", "処理": "最下位の1ビットを除いた値が0になるかを調べ、0以下の値は偽とする", "引数": {"n": "判定する整数"}, "戻り値": "2のべき乗なら True、そうでなければ False", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _is_power_of_two(n: int) -> bool:
    # 0 以下は 2 のべき乗ではない
    if n <= 0:
        return False
    # 2 のべき乗は 2 進数で 1 が 1 つだけなので、n & (n-1) が 0 になる
    return (n & (n - 1)) == 0
