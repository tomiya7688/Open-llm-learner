# 判断: 純粋関数。副作用なし。


# {"責務":"整数の引数が int であるかを検査する","処理":"bool と int 以外を TypeError にする","引数":"value: 検査する値、name: エラー文に出す引数名","戻り値":"なし","エラー":"int でない、または bool の場合 TypeError"}
def _check_int(value, name: str) -> None:
    # bool は int のサブクラスなので、先に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")


# {"責務":"保存容量の余裕を表示文字列にする","処理":"空き容量から必要量を引き、負なら「不足」、0 以上なら「余り」として小数1桁の GB 表記にする","引数":"free_gb: 空き容量（int 0 以上）、need_gb: 必要量（int 0 以上）","戻り値":"「余り N.N GB」または「不足 N.N GB」","エラー":"型が int でない・bool は TypeError、0 未満は ValueError"}
def neo_storage_margin_text(free_gb: int, need_gb: int) -> str:
    # 型を先に検査し、不正な値を計算に使わない
    _check_int(free_gb, "free_gb")
    _check_int(need_gb, "need_gb")
    # 容量は量なので負の値は受け付けない
    if free_gb < 0 or need_gb < 0:
        raise ValueError("容量は 0 以上で指定してください")
    # 余りは空き容量から必要量を引いた値で決まる
    margin = free_gb - need_gb
    if margin < 0:
        return f"不足 {abs(margin):.1f} GB"
    return f"余り {margin:.1f} GB"
