# 判断: 純粋関数。副作用なし。
import math


# {"責務":"前回との差を符号付きの表示文字列にする","処理":"差を小数1桁に丸め、0なら±0.0、正なら+、負なら-を付ける","引数":"delta 前回との差の float。NaN と無限大は不可","戻り値":"str 「+N.N」「-N.N」「±0.0」のいずれか","エラー":"型が float でなければ TypeError。NaN または無限大は ValueError"}
def neo_eval_delta_text_u9376(delta):
    # 型は float だけを受け付ける。bool と int は型違いとして拒否する。
    if type(delta) is not float:
        raise TypeError("delta は float が必要です")
    # NaN と無限大は表示できないので拒否する。
    if math.isnan(delta) or math.isinf(delta):
        raise ValueError("delta は有限の数が必要です")
    # 小数1桁に丸めてから判定し、-0.04 のような値も ±0.0 として扱う。
    rounded = round(delta, 1)
    if rounded == 0:
        return "±0.0"
    return f"{rounded:+.1f}"
