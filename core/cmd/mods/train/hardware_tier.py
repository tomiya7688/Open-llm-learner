"""ハードウェアを区分（storage_only・cpu_only・low_ram・workstation・gaming）に分類する純粋関数を提供するモジュール。

設計書 docs/design/user-utilities-17.md の 17.2 に従う。
画面・学習本体からは呼び出さず、単体で検査できる判定だけを持つ。
標準ライブラリのみに依存する。
"""

import math


# classify_hardware
# {
#   "責務": "GPU の VRAM 量・RAM 量・GPU の有無から、ハードウェアの区分名を 1 つ返す。",
#   "処理": "引数を先に検証し、不正な値は判定に入れない。その後、次の優先順位で最初に当てはまった区分を返す。1) GPU も RAM も 4 GB 未満なら storage_only。2) GPU が無ければ cpu_only。3) RAM が 8 GB 未満なら low_ram。4) VRAM が 24 GB 超なら workstation。5) それ以外は gaming。",
#   "引数": {
#     "vram_gb": "GPU のメモリ量（GB、0 以上の数）。GPU が無い場合は 0 を渡す。",
#     "ram_gb": "システムメモリ量（GB、0 以上の数）。",
#     "has_gpu": "GPU が利用可能なら True、無ければ False。"
#   },
#   "戻り値": {
#     "tier": "区分名。storage_only・cpu_only・low_ram・workstation・gaming のいずれか。"
#   },
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "vram_gb または ram_gb が数値でない（bool を含む）場合は TypeError。負の値または NaN の場合は ValueError。",
#   "補足": "境界値は設計書どおり、4 GB・8 GB・24 GB を含まない比較（未満・超）で判定する。gaming は VRAM 8〜24 GB の想定だが、優先順位で先に決まらなかった残りをすべて gaming とする。has_gpu の型は検査せず、真偽として扱う。"
# }
def classify_hardware(vram_gb: float, ram_gb: float, has_gpu: bool) -> str:
    # 数値の型と値を先に検査し、不正な入力で判定を始めない。
    vram = _check_amount("vram_gb", vram_gb)
    ram = _check_amount("ram_gb", ram_gb)

    # 優先順位どおりに判定し、最初に当てはまった区分を返す。
    if vram < 4 and ram < 4:
        return "storage_only"
    if not has_gpu:
        return "cpu_only"
    if ram < 8:
        return "low_ram"
    if vram > 24:
        return "workstation"
    return "gaming"


# _check_amount
# {
#   "責務": "容量の引数（GB）が数値で、0 以上であることを検査する。",
#   "処理": "bool を除く int・float 以外なら TypeError。NaN または負の値なら ValueError。合格した値を float にして返す。",
#   "引数": {
#     "name": "エラーメッセージに出す引数名。",
#     "value": "検査する値。"
#   },
#   "戻り値": {
#     "amount": "検査に合格した値（float）。"
#   },
#   "副作用": "なし。",
#   "エラー": "数値でない（bool を含む）なら TypeError。NaN または負の値なら ValueError。",
#   "補足": "無限大は 0 以上の数として受け付ける。"
# }
def _check_amount(name: str, value) -> float:
    # bool は int の部分型だが、容量としては不正なので先に弾く。
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は数値で指定してください")
    # NaN は比較が成り立たないので、負の値と同じく不正として扱う。
    if math.isnan(value) or value < 0:
        raise ValueError(f"{name} は 0 以上の数で指定してください")
    return float(value)
