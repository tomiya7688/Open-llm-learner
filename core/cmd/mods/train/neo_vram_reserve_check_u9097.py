# 判断: 純粋関数。副作用なし。
import math


# {"責務":"GB の数値を検査して float にする","処理":"bool と非数値を TypeError で弾き、NaN と無限大を ValueError にし、float にして返す","引数":{"value":"検査する値","name":"エラー文に出す引数名"},"戻り値":"float に変換した値","エラー":{"TypeError":"value が int/float 以外、または bool","ValueError":"NaN または無限大"}}
def _as_gb(value, name: str) -> float:
    # bool は int のサブクラスなので、数値判定より前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は数値で指定してください")
    result = float(value)
    # NaN と無限大は大小比較の結果が信用できないので拒否する
    if math.isnan(result) or math.isinf(result):
        raise ValueError(f"{name} は有限の数にしてください")
    return result


# {"責務":"残す VRAM が全体の範囲内かを検査する","処理":"型と値を検査し、残す量が 0 未満または全体が 0 以下なら ValueError、残す量が全体を超えたら problems を付けて返す","引数":{"reserve_gb":"残す VRAM（GB、0 以上）","total_gb":"全体の VRAM（GB、0 より大きい）"},"戻り値":"{ok: bool, problems: [str]} の dict","エラー":{"TypeError":"引数が int/float 以外、または bool","ValueError":"残す量が負、全体が 0 以下、または NaN・無限大"}}
def neo_vram_reserve_check_u9097(reserve_gb: float, total_gb: float) -> dict:
    # 型と有限性を先に確かめ、不正な値で比較しないようにする
    reserve = _as_gb(reserve_gb, "reserve_gb")
    total = _as_gb(total_gb, "total_gb")
    if reserve < 0.0:
        raise ValueError("reserve_gb は 0 以上にしてください")
    if total <= 0.0:
        raise ValueError("total_gb は 0 より大きくしてください")
    # 残す量が全体を超えたときだけ問題として記録する
    problems = []
    if reserve > total:
        problems.append("残す VRAM が多すぎる")
    return {"ok": not problems, "problems": problems}
