# 判断: 純粋関数。副作用なし。

# オフロード方式から速さの目安への対応表
_COST_LABELS = {"none": "速い", "cpu": "やや遅い", "disk": "遅い"}


# {"責務":"オフロード方式から速さの目安の文言を作る","処理":"str 型を確認し、none・cpu・disk を「速い」「やや遅い」「遅い」に変換する。他の値は ValueError","引数":{"mode":"オフロード方式（str）: none・cpu・disk のどれか"},"戻り値":"速さの目安の文言（str）","エラー":{"TypeError":"mode が str でない（bool を含む）","ValueError":"none・cpu・disk 以外の値"}}
def neo_offload_cost_text(mode: str) -> str:
    # 型を先に確認する（bool は int 扱いになるため除外する）
    if isinstance(mode, bool) or not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 対応表にない方式は仕様外なので拒否する
    if mode not in _COST_LABELS:
        raise ValueError("mode は none・cpu・disk のどれかにしてください")
    return _COST_LABELS[mode]
