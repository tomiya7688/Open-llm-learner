# neo_offload_check.py: 退避の予定の VRAM 合計が上限以内かを確かめる。純粋関数のみで、GPU の問い合わせは行わない。
# 判断: 予定の各要素は dict とし、name は空でない str、vram_mb は bool を除く int で 0 以上に限る。型違いは TypeError、範囲外と必須キーの欠落は ValueError。上限ちょうどは ok とする。余分なキーは無視する。

from typing import Any


# {"責務": "退避の予定の VRAM 合計が上限以内かを判定する",
#  "処理": ["vram_limit_mb が bool でない正の int であることを確かめる", "plan が list で、各要素の name と vram_mb を確かめる", "vram_mb を合計する", "合計が上限以下なら ok、超えたら超過分を付けて返す"],
#  "引数": {"plan": "各要素が {\"name\": str, \"vram_mb\": int（0 以上）} の list", "vram_limit_mb": "VRAM の上限（1 以上の int, MB）"},
#  "戻り値": {"ok": "合計が上限以下なら True", "total_mb": "合計（int, MB）", "over_mb": "超えた場合のみ。超過分（int, MB）"},
#  "エラー": {"TypeError": "plan が list でない、要素が dict でない、name が str でない、vram_mb・vram_limit_mb が int でない（bool を含む）", "ValueError": "name が空、vram_mb が負、vram_limit_mb が 0 以下、必須キーが無い"}}
def check_offload(plan: list, vram_limit_mb: int) -> dict[str, Any]:
    # 上限が bool でない正の int であることを確かめる
    if isinstance(vram_limit_mb, bool) or not isinstance(vram_limit_mb, int):
        raise TypeError("vram_limit_mb は int である必要があります")
    if vram_limit_mb <= 0:
        raise ValueError("vram_limit_mb は 1 以上である必要があります")

    # 予定が list であることを確かめる
    if not isinstance(plan, list):
        raise TypeError("plan は list である必要があります")

    total = 0
    for item in plan:
        if not isinstance(item, dict):
            raise TypeError("plan の要素は dict である必要があります")
        for key in ("name", "vram_mb"):
            if key not in item:
                raise ValueError(f"plan の要素に {key} がありません")

        # name は空でない str であることを確かめる
        name = item["name"]
        if not isinstance(name, str):
            raise TypeError("name は str である必要があります")
        if name.strip() == "":
            raise ValueError("name が空です")

        # vram_mb は bool を除く 0 以上の int であることを確かめる
        vram = item["vram_mb"]
        if isinstance(vram, bool) or not isinstance(vram, int):
            raise TypeError(f"{name} の vram_mb は int である必要があります")
        if vram < 0:
            raise ValueError(f"{name} の vram_mb は 0 以上である必要があります")
        total += vram

    # 合計が上限以下なら ok、超えたら超過分を返す
    if total <= vram_limit_mb:
        return {"ok": True, "total_mb": total}
    return {"ok": False, "total_mb": total, "over_mb": total - vram_limit_mb}
