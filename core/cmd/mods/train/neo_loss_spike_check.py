# 判断: 損失の急上昇は「今回が前回の 2 倍を超えた時」とし、ちょうど 2 倍は ok にする。bool と有限でない値は拒否する。
import math


# {"責務": "前回と今回の損失を比べ、損失が急上昇していないかを判定する", "処理": "型と範囲を検査し、今回の損失が前回の 2 倍を超えていれば problems に「損失が急上昇」を入れる", "引数": {"prev_loss": "前回の損失（0 以上の有限な数）", "loss": "今回の損失（0 以上の有限な数）"}, "戻り値": "{\"ok\": 問題が無ければ True, \"problems\": 問題を説明する文字列の列}", "エラー": {"TypeError": "prev_loss または loss が数値でない（bool を含む）", "ValueError": "prev_loss または loss が負または有限でない"}}
def neo_loss_spike_check(prev_loss: float, loss: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(prev_loss, bool) or not isinstance(prev_loss, (int, float)):
        raise TypeError("prev_loss は数値で指定してください")
    if isinstance(loss, bool) or not isinstance(loss, (int, float)):
        raise TypeError("loss は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(prev_loss) or prev_loss < 0:
        raise ValueError("prev_loss は 0 以上の有限な値である必要があります")
    if not math.isfinite(loss) or loss < 0:
        raise ValueError("loss は 0 以上の有限な値である必要があります")
    # 今回が前回の 2 倍を超えたら急上昇とみなす（ちょうど 2 倍は ok）
    if loss > 2 * prev_loss:
        return {"ok": False, "problems": ["損失が急上昇"]}
    return {"ok": True, "problems": []}
