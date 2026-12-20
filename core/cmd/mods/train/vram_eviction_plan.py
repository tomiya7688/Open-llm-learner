"""GPU メモリ（VRAM）の退避計画を求める純粋関数を提供するモジュール。

画面・学習本体からは呼び出さず、単体で検査できる計算だけを持つ。
標準ライブラリのみに依存する。
"""

import math


# _check_need_mb
# {
#   "責務": "必要量（need_mb）が正の int（bool を除く）であることを確かめる。",
#   "処理": "bool・int 以外・0 以下なら ValueError にする。",
#   "引数": {"need_mb": "確かめる必要量（MB）。"},
#   "戻り値": "なし。",
#   "副作用": "なし。",
#   "エラー": "int でない・bool・0 以下の時は ValueError。",
#   "補足": "bool は int の部分型なので、数量として誤って通さないために先に除く。"
# }
def _check_need_mb(need_mb):
    if isinstance(need_mb, bool) or not isinstance(need_mb, int):
        raise ValueError("need_mb は int で指定してください")
    if need_mb <= 0:
        raise ValueError("need_mb は 1 以上で指定してください")


# _check_block
# {
#   "責務": "GPU 上のブロック 1 件（name・mb・idle_seconds）の型と値を確かめる。",
#   "処理": "dict であること、name が str、mb が 0 以上の int（bool を除く）、idle_seconds が 0 以上の有限な数（bool を除く）であることを確かめる。",
#   "引数": {"block": "確かめるブロック（dict）。", "index": "エラーメッセージに出す位置番号。"},
#   "戻り値": "なし。",
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "条件を満たさない時、または必要なキーが無い時は ValueError。",
#   "補足": "キーの欠落も不正な入力として ValueError にまとめる。"
# }
def _check_block(block, index):
    if not isinstance(block, dict):
        raise ValueError(f"blocks[{index}] は dict で指定してください")
    for key in ("name", "mb", "idle_seconds"):
        if key not in block:
            raise ValueError(f"blocks[{index}] に {key} がありません")

    name = block["name"]
    if not isinstance(name, str):
        raise ValueError(f"blocks[{index}].name は str で指定してください")

    mb = block["mb"]
    if isinstance(mb, bool) or not isinstance(mb, int) or mb < 0:
        raise ValueError(f"blocks[{index}].mb は 0 以上の int で指定してください")

    idle = block["idle_seconds"]
    if isinstance(idle, bool) or not isinstance(idle, (int, float)):
        raise ValueError(f"blocks[{index}].idle_seconds は数値で指定してください")
    if not math.isfinite(idle) or idle < 0:
        raise ValueError(f"blocks[{index}].idle_seconds は 0 以上の有限な数で指定してください")


# plan_eviction
# {
#   "責務": "GPU に載っているブロックから、必要量を満たすための退避候補と解放量を求める。",
#   "処理": "blocks を idle_seconds の大きい順（同値は name の順）に並べ、解放量の合計が need_mb 以上になるまで先頭から追加する。全部を追加しても足りない時は、全候補を退避して enough を False にする。",
#   "引数": {
#     "blocks": "GPU に載っているブロックの列。各要素は {\"name\": str, \"mb\": int, \"idle_seconds\": float}。",
#     "need_mb": "必要な空き容量（MB、1 以上の int）。"
#   },
#   "戻り値": {
#     "evict": "退避するブロック名の列（退避する順）。",
#     "freed_mb": "退避によって解放される合計量（MB、int）。",
#     "enough": "freed_mb が need_mb 以上なら True、足りないなら False。"
#   },
#   "副作用": "なし。blocks は変更しない。",
#   "エラー": "need_mb が int でない・bool・0 以下、blocks が list でない、または要素の型・値が不正な時は ValueError。",
#   "補足": "blocks が空なら evict は空、freed_mb は 0、enough は False になる。"
# }
def plan_eviction(blocks: list[dict], need_mb: int) -> dict:
    # 引数の検証を先に行い、不正な値は計算に入れない。
    _check_need_mb(need_mb)
    if not isinstance(blocks, list):
        raise ValueError("blocks は list で指定してください")
    for index, block in enumerate(blocks):
        _check_block(block, index)

    # 退避しやすい順（待機時間の長い順、同値は name の順）に並べる。
    ordered = sorted(blocks, key=lambda b: (-b["idle_seconds"], b["name"]))

    evict: list[str] = []
    freed_mb = 0
    for block in ordered:
        # 必要量を満たした時点で止める。
        if freed_mb >= need_mb:
            break
        evict.append(block["name"])
        freed_mb += block["mb"]

    return {
        "evict": evict,
        "freed_mb": freed_mb,
        "enough": freed_mb >= need_mb,
    }
