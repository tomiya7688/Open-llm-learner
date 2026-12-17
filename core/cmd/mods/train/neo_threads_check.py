# 判断: 型違い（bool を含む）は TypeError、範囲外（1 未満・512 超）は ValueError にせず problems に入れて ok を False にする。note は有効な範囲で 64 を超えた時だけ付け、範囲外では空にする。
# 有効なスレッド数の下限と上限。この範囲の外は実行前に利用者へ知らせる
MIN_THREADS = 1
MAX_THREADS = 512
# コア数を超えやすくなる境界。ここを超えた有効値にだけ注意文を出す
NOTE_THRESHOLD = 64
NOTE_TEXT = "コア数を超える指定は性能が落ちることがあります"


# {"責務": "スレッド数を検査し、問題の一覧と注意文を返す", "処理": "型を確認し、範囲（1〜512）を確認し、有効な範囲で 64 を超える値にだけ注意文を付ける", "引数": {"threads": "スレッド数。int（bool は不可）"}, "戻り値": "ok（問題なしなら True）、problems（問題の日本語文のリスト）、note（注意文。なければ空文字）を持つ dict", "エラー": {"TypeError": "threads が int でない、または bool"}}
def check_threads(threads: int) -> dict:
    # bool は int のサブクラスなので isinstance だけでは True が 1 として通ってしまう。先に除外する
    if isinstance(threads, bool) or not isinstance(threads, int):
        raise TypeError("threads は int で指定してください")

    # 範囲外は例外にせず problems に積む。画面に一覧で出し、利用者が直せるようにするため
    problems = []
    if threads < MIN_THREADS or threads > MAX_THREADS:
        problems.append(
            f"threads は {MIN_THREADS} 以上 {MAX_THREADS} 以下にしてください"
        )

    # 注意文は有効な範囲の中で 64 を超えた時だけ付ける。範囲外の値に注意を重ねると原因が見えにくくなるため空にする
    note = ""
    if not problems and threads > NOTE_THRESHOLD:
        note = NOTE_TEXT

    # ok は problems が空かどうかだけで決める。二つの値がずれないように一箇所で作る
    return {"ok": not problems, "problems": problems, "note": note}
