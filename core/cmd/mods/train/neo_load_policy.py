# 負荷モードに応じて使う CPU コア数と GPU の使用割合を決める純粋な関数。読み込みやファイル I/O はしない。標準ライブラリのみ。
# 判断: mode は "idle"・"responding"・"full" の3つだけを受け付ける（大文字や前後の空白は不可）
# 判断: cpu_count は int（bool は不可）で、1 以上を要求する
# 判断: idle の CPU コア数は cpu_count の半分（切り捨て）で、最低 1 にする
# 判断: responding は応答を優先し、CPU 1 コアと GPU 0.5 に固定する（cpu_count に関係なく）
# 判断: gpu_share は 0.0〜1.0 の float で返す


# {"責務":{"load_policy":"負荷モードと CPU 数から、使う CPU コア数と GPU の使用割合を返す"},
#  "処理":["mode が str か確かめ、既定の3モードのいずれかか確かめる","cpu_count が int で 1 以上か確かめる","mode ごとの CPU コア数と GPU の使用割合を決める","結果を辞書にして返す"],
#  "引数":{"mode":"負荷モード。\"idle\"・\"responding\"・\"full\" のいずれか","cpu_count":"この機械の論理 CPU 数（1 以上）"},
#  "戻り値":{"cpu_cores":"使う CPU コア数（int、1 以上）","gpu_share":"使う GPU の割合（float、0.0〜1.0）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"mode が str でない時、cpu_count が int でない（bool を含む）時","ValueError":"mode が既定の3つ以外の時、cpu_count が 1 未満の時"},
#  "補足":["idle は裏で動かす時の既定、responding は利用者の操作への応答を優先する時、full は全力の時","responding の GPU 割合は 0.5 で、応答のための余裕を残す"]}
def load_policy(mode: str, cpu_count: int) -> dict:
    # 型を確かめる
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    if isinstance(cpu_count, bool) or not isinstance(cpu_count, int):
        raise TypeError("cpu_count は int で指定してください")

    # 値を確かめる
    if mode not in ("idle", "responding", "full"):
        raise ValueError("mode は idle・responding・full のいずれかにしてください")
    if cpu_count < 1:
        raise ValueError("cpu_count は 1 以上にしてください")

    # モードごとに CPU コア数と GPU の使用割合を決める
    if mode == "idle":
        # 半分（切り捨て）を使い、最低 1 コアは確保する
        cpu_cores = max(1, cpu_count // 2)
        gpu_share = 0.8
    elif mode == "responding":
        # 応答を優先し、CPU は 1 コアに抑える
        cpu_cores = 1
        gpu_share = 0.5
    else:
        # 全力
        cpu_cores = cpu_count
        gpu_share = 1.0

    return {"cpu_cores": cpu_cores, "gpu_share": gpu_share}
