# 判断: 書き込み量は 0 以上、上限は 0 より大きい有限な数とする。上限と同じ値は ok とする（超えた時だけ問題）。数値でない・bool は TypeError、範囲外や有限でない値は ValueError とする。
import math


# {"責務": "ディスク書き込み量が上限以下かを判定する", "処理": "write_mb_s が limit_mb_s 以下なら ok、超えていれば problems に「書き込みが多すぎる」を入れる", "引数": {"write_mb_s": "書き込み量（MB/秒）。0 以上の有限な数", "limit_mb_s": "上限（MB/秒）。0 より大きい有限な数"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "どちらかが数値でない（bool を含む）", "ValueError": "write_mb_s が負または有限でない、または limit_mb_s が 0 以下または有限でない"}}
def neo_disk_io_warn_check(write_mb_s: float, limit_mb_s: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(write_mb_s, bool) or not isinstance(write_mb_s, (int, float)):
        raise TypeError("write_mb_s は数値で指定してください")
    if isinstance(limit_mb_s, bool) or not isinstance(limit_mb_s, (int, float)):
        raise TypeError("limit_mb_s は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(write_mb_s) or write_mb_s < 0:
        raise ValueError("write_mb_s は 0 以上の有限な値である必要があります")
    if not math.isfinite(limit_mb_s) or limit_mb_s <= 0:
        raise ValueError("limit_mb_s は 0 より大きい有限な値である必要があります")
    # 上限以下なら問題なし、超えたら問題を 1 件入れる
    if write_mb_s <= limit_mb_s:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["書き込みが多すぎる"]}
