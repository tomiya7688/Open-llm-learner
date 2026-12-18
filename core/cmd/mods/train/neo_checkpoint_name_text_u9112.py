# 判断: 純粋関数。副作用なし。


# 名前とステップの間に入れる区切り
_STEP_PREFIX = "-step"
# ステップ番号を埋めるゼロ埋めの桁数
_STEP_WIDTH = 8


# {"責務":"チェックポイント名と step から保存名の文字列を作る","処理":"型と範囲を確認し、名前に -step と 8 桁ゼロ埋めの step を付ける","引数":"name: チェックポイント名（str、空でない）。step: ステップ番号（int 0 以上）","戻り値":"「名前-step00000000」の形の文字列（str）","エラー":"name が str でない・空、step が bool・非 int は TypeError。空や step 負は ValueError"}
def neo_checkpoint_name_text_u9112(name: str, step: int) -> str:
    # 名前は str でなければならない（型違いは TypeError）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # step は bool を含め int 以外を受け付けない
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    # 空の名前と負のステップは仕様外なので ValueError
    if name == "":
        raise ValueError("name は空でない文字列で指定してください")
    if step < 0:
        raise ValueError("step は 0 以上で指定してください")
    # 8 桁のゼロ埋めで並び順を揃える
    return f"{name}{_STEP_PREFIX}{step:0{_STEP_WIDTH}d}"
