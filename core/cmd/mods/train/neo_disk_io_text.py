# 判断: 未指定（None）や文字列などの非数は TypeError、bool も数値として扱わず TypeError とする。負の値・NaN・無限大は表示できないため ValueError とする。表示は小数 1 桁に丸める。
import math

# 表示する単位。画面の文言と合わせるため定数にしている
UNIT = "MB/s"


# {"責務": "書き込み速度の値が数値であるかを判定する", "処理": "bool を除く int/float かどうかを確認する", "引数": {"speed_mb_s": "判定する値"}, "戻り値": "なし（型が違えば例外を送出する）", "エラー": {"TypeError": "speed_mb_s が int/float 以外、または bool の場合"}}
def _require_number(speed_mb_s) -> None:
    # bool は int のサブクラスなので、数値として扱う前に明示的に除外する
    if isinstance(speed_mb_s, bool) or not isinstance(speed_mb_s, (int, float)):
        raise TypeError("speed_mb_s は数値で指定してください")


# {"責務": "書き込み速度を「書き込み 120.5 MB/s」の形の表示文字列にする", "処理": "型を確認し、負・NaN・無限大は ValueError にする。有効な値は小数 1 桁に丸めて単位を付ける", "引数": {"speed_mb_s": "書き込み速度（MB/s）。0 以上の int または float"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "speed_mb_s が int/float 以外（bool を含む）の場合", "ValueError": "speed_mb_s が負、NaN、または無限大の場合"}}
def disk_write_text(speed_mb_s: float) -> str:
    _require_number(speed_mb_s)
    # NaN と無限大は表示しても意味がないため、先に有限性を確認する
    if not math.isfinite(speed_mb_s):
        raise ValueError("speed_mb_s は有限な値である必要があります")
    # 負の速度は物理的にありえないため、表示せずに例外で知らせる
    if speed_mb_s < 0:
        raise ValueError("speed_mb_s は 0 以上である必要があります")
    # 小数 1 桁の書式にする。浮動小数点の表現により、0.25 のような境界は 0.2 になる点に注意する
    return f"書き込み {speed_mb_s:.1f} {UNIT}"
