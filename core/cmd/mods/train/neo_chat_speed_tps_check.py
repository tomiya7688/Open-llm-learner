# 判断: 純粋関数。副作用なし。
import math


# {"責務":"生成の速さが 0.1 以上 1000 以下かを検査する","処理":"型を検査し、範囲内なら ok、範囲外なら problems に理由を入れて返す","引数":{"speed":"生成の速さ（float、トークン毎秒）"},"戻り値":"{ok: bool, problems: [str]}","エラー":{"TypeError":"speed が float でない（int と bool を含む）"},"副作用":"なし"}
def neo_chat_speed_tps_check(speed: float) -> dict:
    # bool は int の一種なので先に拒否する。int も仕様上 float 限定のため拒否する
    if isinstance(speed, bool) or not isinstance(speed, float):
        raise TypeError("speed は float で指定してください")
    # NaN は比較が全て偽になるため、範囲判定より前に範囲外として扱う
    if math.isnan(speed):
        return {"ok": False, "problems": ["生成の速さが範囲外です"]}
    # 境界値 0.1 と 1000 を含む範囲を ok とする
    if 0.1 <= speed <= 1000.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["生成の速さが範囲外です"]}
