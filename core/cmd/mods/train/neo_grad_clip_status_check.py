# 判断: ノルムが上限ちょうどの場合はクリップ発動としない（超えた時だけ発動）。ノルムが負または有限でない、上限が正でない場合は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "勾配ノルムが上限を超えてクリップが発動するかを検査する", "処理": "norm と limit を検査し、norm が limit を超えれば {ok:false} と「クリップ発動」、以下なら {ok:true} を返す", "引数": {"norm": "勾配ノルム。0 以上の有限な float", "limit": "クリップ上限。正の有限な float"}, "戻り値": "{ok: bool, problems: list[str]} の dict", "エラー": {"TypeError": "norm または limit が数値でない（bool を含む）", "ValueError": "norm が負または有限でない、または limit が正でなく有限でない"}}
def grad_clip_status_check(norm: float, limit: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(norm, bool) or not isinstance(norm, (int, float)):
        raise TypeError("norm は数値で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, (int, float)):
        raise TypeError("limit は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(norm) or norm < 0:
        raise ValueError("norm は 0 以上の有限な値である必要があります")
    if not math.isfinite(limit) or limit <= 0:
        raise ValueError("limit は正の有限な値である必要があります")
    # 上限を超えた時だけクリップ発動とする
    if norm > limit:
        return {"ok": False, "problems": ["クリップ発動"]}
    return {"ok": True, "problems": []}
