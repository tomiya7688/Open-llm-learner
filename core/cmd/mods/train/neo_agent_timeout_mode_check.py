# 判断: 純粋関数。副作用なし。
# {"責務":"時間の上限が既定の 3 種類のいずれかかを確認し、問題点を一覧にする","処理":"str 型を確認し、short・normal・long 以外なら問題点を problems に入れて ok を false にする","引数":{"mode":"時間の上限（str）"},"戻り値":{"ok":"short・normal・long のいずれかなら true、それ以外は false","problems":"問題点の文字列の一覧（問題がなければ空）"},"エラー":{"TypeError":"mode が str でない場合"}}
def neo_agent_timeout_mode_check(mode):
    # 型を確認する
    if not isinstance(mode, str):
        raise TypeError("mode は str である必要があります")
    # 許容する識別子の一覧に含まれなければ問題点として記録する
    problems = []
    if mode not in ("short", "normal", "long"):
        problems.append("mode は short・normal・long のいずれかである必要があります")
    return {"ok": len(problems) == 0, "problems": problems}
