# 縫い代を足して裁つ寸法を求める（U4521）。仕上がりの寸法と縫い代を引数で受け取り、裁つ寸法を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"仕上がりの寸法と縫い代から裁つ寸法を求める"},
#  "処理":["_check_number: 数値として有効か確かめる","cut_size: 両側の縫い代を足して裁つ寸法を求める"],
#  "補足":"縫い代は仕上がりの両側に付くため、縫い代の二倍を足す。"}
import math


# {"責務":{"_check_number":"値が有限の実数（bool を除く）か確かめ、違えば拒否する"},
#  "処理":["bool と数値以外を拒否する","nan や無限大を拒否する","負の値は name に応じて呼び出し側で拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"float":"確かめた値を float にしたもの"},
#  "エラー":"数値でない、bool、nan、無限大の時は ValueError"}
def _check_number(value, name):
    # True や False は数値として扱わず、推測せずに拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数で指定してください")
    return float(value)


# {"責務":{"cut_size":"仕上がりの寸法と縫い代から、裁つ寸法（cm）を求める"},
#  "処理":["仕上がり寸法と縫い代を数値として確かめる","縫い代が負なら拒否する","仕上がり寸法が負なら拒否する","仕上がり寸法に縫い代の二倍を足す"],
#  "引数":{"finished_cm":"仕上がりの寸法（cm）","seam_cm":"片側の縫い代（cm）"},
#  "戻り値":{"float":"裁つ寸法（cm）"},
#  "エラー":"数値でない、有限でない、仕上がり寸法や縫い代が負の時は ValueError"}
def cut_size(finished_cm, seam_cm):
    finished = _check_number(finished_cm, "仕上がりの寸法")
    seam = _check_number(seam_cm, "縫い代")
    if finished < 0:
        raise ValueError("仕上がりの寸法は負にできません")
    if seam < 0:
        raise ValueError("縫い代は負にできません")

    # 縫い代は両側に付くので、二倍を足す
    return finished + 2 * seam
