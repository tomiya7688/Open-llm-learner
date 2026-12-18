# 判断: 純粋関数。副作用なし。
import math


# {"責務": "生成の速さが下限以上か検査する", "処理": "両方の型と NaN・負を検査し、速さが下限以上なら ok、未満なら「生成が遅い」を problems に入れる", "引数": {"speed": "生成の速さ（float、トークン毎秒、0 以上）", "minimum": "下限（float、0 以上）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]}", "エラー": {"TypeError": "speed または minimum が int/float でない、または bool", "ValueError": "speed または minimum が NaN、または負"}}
def neo_chat_tokens_per_sec_check(speed: float, minimum: float) -> dict:
    # 両方の引数を同じ規則で検査する。bool は int として扱わない
    for name, value in (("speed", speed), ("minimum", minimum)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
        # NaN は比較が全て偽になるため、判定より前に弾く
        if math.isnan(float(value)):
            raise ValueError(f"{name} は NaN にできません")
        # 速さも下限も毎秒の量なので負は仕様外
        if value < 0:
            raise ValueError(f"{name} は 0 以上である必要があります")
    # 下限と同じ速さは ok とする（境界を含む）
    if speed >= minimum:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["生成が遅い"]}
