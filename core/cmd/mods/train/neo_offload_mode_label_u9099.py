# 判断: 純粋関数。副作用なし。
from typing import Final

# オフロード方式と表示名の対応。キーは仕様表の none・cpu・disk に一致させる
_OFFLOAD_LABELS: Final[dict] = {"none": "なし", "cpu": "CPU へ退避", "disk": "ストレージへ退避"}


# {"責務":"オフロード方式を日本語の表示名にする","処理":"str 以外を TypeError で弾き、対応表に無い値は ValueError にし、あれば表示名を返す","引数":{"mode":"none・cpu・disk のいずれかの str"},"戻り値":"「なし」「CPU へ退避」「ストレージへ退避」のいずれかの str","エラー":{"TypeError":"mode が str でない","ValueError":"none・cpu・disk 以外の文字列"}}
def neo_offload_mode_label_u9099(mode: str) -> str:
    # 型が違う値は文字列比較の前に弾く
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 対応表に無い値は表示名を作れないので拒否する
    if mode not in _OFFLOAD_LABELS:
        raise ValueError("mode は none・cpu・disk のいずれかです")
    return _OFFLOAD_LABELS[mode]
