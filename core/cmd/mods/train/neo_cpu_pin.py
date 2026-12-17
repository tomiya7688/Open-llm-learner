# 負荷モードと CPU 数から、学習に使う CPU スレッド数を返す純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリと neo_load_policy のみ。
# 判断: スレッド数は neo_load_policy.load_policy の cpu_cores をそのまま使う（ここで別の数に変えない）
# 判断: mode と cpu_count の検査は neo_load_policy に任せ、ここでは再検査しない（例外はそのまま透過させる）

from __future__ import annotations

from neo_load_policy import load_policy


# {"責務":{"threads_for":"負荷モードと CPU 数から、使う CPU スレッド数を返す"},
#  "処理":["load_policy で mode と cpu_count に応じた設定を得る（不正な値の例外はそのまま投げる）","設定の cpu_cores を取り出して返す"],
#  "引数":{"mode":"負荷モード。\"idle\"・\"responding\"・\"full\" のいずれか","cpu_count":"この機械の論理 CPU 数（1 以上）"},
#  "戻り値":{"threads":"使う CPU スレッド数（int、1 以上）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"neo_load_policy.load_policy が投げる（mode が str でない、cpu_count が int でない）","ValueError":"neo_load_policy.load_policy が投げる（mode が既定の3つ以外、cpu_count が 1 未満）"},
#  "補足":["戻り値は load_policy の cpu_cores と同じ値になる"]}
def threads_for(mode: str, cpu_count: int) -> int:
    # 負荷モードの設定を得る（不正な値はここで例外になる）
    policy = load_policy(mode, cpu_count)

    # 使う CPU コア数（スレッド数）を返す
    return policy["cpu_cores"]
