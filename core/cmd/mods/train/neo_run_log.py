# neo_run_log.py: 計画の指紋と結果の要約から、実行の記録の辞書を作る。純粋関数のみで、外部接続・ファイル書き込みは行わない。
# 判断: 指紋は前後の空白を除いて空なら ValueError、型違いは TypeError とする。final_loss は bool を除く int/float に限り、非有限は ValueError。steps は bool を除く int に限り、負は ValueError。必須キーの欠落は ValueError とし、余分なキーは無視する。

import math


# {"責務": "実行の記録の辞書 {fingerprint, steps, final_loss} を作る",
#  "処理": ["指紋が str で空でないことを確かめる", "summary が dict で、steps と final_loss のキーがあることを確かめる", "steps の型と 0 以上を確かめる", "final_loss の型を確かめて float にし、有限であることを確かめる", "辞書を組み立てて返す"],
#  "引数": {"fingerprint": "計画の指紋（空でない str）", "summary": "steps と final_loss を持つ dict"},
#  "戻り値": {"fingerprint": "入力の指紋そのもの（str）", "steps": "0 以上の int", "final_loss": "有限の float"},
#  "エラー": {"TypeError": "指紋が str でない、summary が dict でない、steps が int でない、final_loss が数でない", "ValueError": "指紋が空、必須キーが無い、steps が負、final_loss が有限でない、または float に変換できない"}}
def make_run_log(fingerprint: str, summary: dict) -> dict:
    # 指紋が str で、空白だけでないことを確かめる
    if not isinstance(fingerprint, str):
        raise TypeError("fingerprint は str である必要があります")
    if fingerprint.strip() == "":
        raise ValueError("fingerprint が空です")

    # summary が dict で、必要なキーがあることを確かめる
    if not isinstance(summary, dict):
        raise TypeError("summary は dict である必要があります")
    for key in ("steps", "final_loss"):
        if key not in summary:
            raise ValueError(f"summary に {key} がありません")

    # steps は bool を除く int で、0 以上であることを確かめる
    steps = summary["steps"]
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise TypeError("steps は int である必要があります")
    if steps < 0:
        raise ValueError("steps は 0 以上である必要があります")

    # final_loss は bool を除く数で、float にできて有限であることを確かめる
    loss = summary["final_loss"]
    if isinstance(loss, bool) or not isinstance(loss, (int, float)):
        raise TypeError("final_loss は数である必要があります")
    try:
        loss = float(loss)
    except OverflowError as exc:
        raise ValueError("final_loss は float に変換できません") from exc
    if not math.isfinite(loss):
        raise ValueError("final_loss は有限の数である必要があります")

    return {"fingerprint": fingerprint, "steps": steps, "final_loss": loss}
