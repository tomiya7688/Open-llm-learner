# 判断: 純粋関数。副作用なし。
from typing import Final

# 実行の優先度と表示名の対応。キーは仕様表の low・normal・high に一致させる
_PRIORITY_LABELS: Final[dict] = {"low": "低", "normal": "通常", "high": "高"}


# {"責務":"実行の優先度を日本語の表示名にする","処理":"str 以外を TypeError で弾き、対応表に無い値は ValueError にし、あれば表示名を返す","引数":{"priority":"low・normal・high のいずれかの str"},"戻り値":"「低」「通常」「高」のいずれかの str","エラー":{"TypeError":"priority が str でない","ValueError":"low・normal・high 以外の文字列"}}
def neo_cpu_priority_label(priority: str) -> str:
    # 型が違う値は文字列比較の前に弾く
    if not isinstance(priority, str):
        raise TypeError("priority は str で指定してください")
    # 対応表に無い値は表示名を作れないので拒否する
    if priority not in _PRIORITY_LABELS:
        raise ValueError("priority は low・normal・high のいずれかです")
    return _PRIORITY_LABELS[priority]
