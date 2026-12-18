# 判断: 純粋関数。副作用なし。
import math

# 有効なオフロード方式。仕様表の none・cpu・disk に一致させる
_VALID_MODES = ("none", "cpu", "disk")


# {"責務":"GB の数値を検査して float にする","処理":"bool と非数値を TypeError で弾き、NaN・無限大・負の値を ValueError にし、float にして返す","引数":{"value":"検査する値","name":"エラー文に出す引数名"},"戻り値":"float に変換した値","エラー":{"TypeError":"value が int/float 以外、または bool","ValueError":"NaN、無限大、または負の値"}}
def _as_gb(value, name: str) -> float:
    # bool は int のサブクラスなので、数値判定より前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は数値で指定してください")
    result = float(value)
    # NaN と無限大は比較が信用できず、負の VRAM 量は意味を持たないので拒否する
    if math.isnan(result) or math.isinf(result) or result < 0.0:
        raise ValueError(f"{name} は 0 以上の有限の数にしてください")
    return result


# {"責務":"必要な VRAM が足りるか、オフロードで補えるかを検査する","処理":"型と値を検査し、必要量が空き量より大きく、かつオフロードが none のときだけ problems を付けて返す","引数":{"need_vram_gb":"必要な VRAM（GB、0 以上）","free_vram_gb":"空き VRAM（GB、0 以上）","offload":"オフロード方式（none・cpu・disk）"},"戻り値":"{ok: bool, problems: [str]} の dict","エラー":{"TypeError":"数値引数が int/float 以外・bool、または offload が str でない","ValueError":"数値が負・NaN・無限大、または offload が none・cpu・disk 以外"}}
def neo_offload_need_check(need_vram_gb: float, free_vram_gb: float, offload: str) -> dict:
    # 数値と方式の型・値を先に確かめる
    need = _as_gb(need_vram_gb, "need_vram_gb")
    free = _as_gb(free_vram_gb, "free_vram_gb")
    if not isinstance(offload, str):
        raise TypeError("offload は str で指定してください")
    if offload not in _VALID_MODES:
        raise ValueError("offload は none・cpu・disk のいずれかです")
    # オフロードが使えるなら VRAM が足りなくても問題にしない
    problems = []
    if need > free and offload == "none":
        problems.append("VRAM が足りない")
    return {"ok": not problems, "problems": problems}
