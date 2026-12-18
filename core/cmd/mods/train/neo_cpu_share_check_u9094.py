# 判断: 純粋関数。副作用なし。

# {"責務":"学習が使う CPU コア数が全体のコア数以下かを判定する","処理":"両方の値が 1 以上の int か検査し、使う数が全体以下なら ok、超えたら問題を返す","引数":"used: 使う CPU コア数（int 1 以上）、total: 全体のコア数（int 1 以上）","戻り値":"キー ok（bool）と problems（str のリスト）を持つ辞書","エラー":"型が違えば TypeError、1 未満は ValueError","副作用":"なし"}
def neo_cpu_share_check_u9094(used, total):
    # 各引数の型と下限を先に検査する
    _require_core_count(used, "used")
    _require_core_count(total, "total")
    if used <= total:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["コア数が多すぎる"]}


def _require_core_count(value, name):
    # bool は int として扱わず TypeError にする
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")
    if value < 1:
        raise ValueError(f"{name} は 1 以上で指定してください")
