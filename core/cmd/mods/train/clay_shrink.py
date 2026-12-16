# 陶土の焼き上がり寸法を求める（U4713）。作る寸法と収縮率を受け取り、焼き上がりの寸法を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"作る寸法と収縮率から、焼き上がりの寸法（cm）を求める"},
#  "処理":["_check_number: 数値として有効か確かめる","fired_size_cm: 収縮率の割合を引いた残りを作る寸法に掛け、0.1 cm 未満を丸める"],
#  "補足":"判断: 収縮率は百分率（例: 12 は 12％）で受け取る。焼き上がりは 作る寸法 × (1 − 収縮率 ÷ 100) とし、小数第一位に丸める。作る寸法は 0 より大きく、収縮率は 0 より大きく 100 未満に限る。"}
import math

_PERCENT = 100.0


# {"責務":{"_check_number":"値が有限の数値（真偽値を除く）か確かめる"},
#  "処理":["真偽値を拒否する","数値でない値と無限大・非数を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない・真偽値・無限大・非数の時は ValueError"}
def _check_number(value, name):
    # 真偽値は数値に見えても寸法として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("%s は数値で指定してください" % name)
    if math.isnan(value) or math.isinf(value):
        raise ValueError("%s は有限の数値で指定してください" % name)
    return value


# {"責務":{"fired_size_cm":"作る寸法と収縮率から、焼き上がりの寸法を求める"},
#  "処理":["作る寸法が 0 より大きいか確かめる","収縮率が 0 より大きく 100 未満か確かめる","作る寸法に（1 − 収縮率 ÷ 100）を掛ける","小数第一位に丸める"],
#  "引数":{"made_cm":"作る寸法（cm、0 より大きい数）","shrink_rate":"収縮率（％、0 より大きく 100 未満の数）"},
#  "戻り値":{"fired_cm":"焼き上がりの寸法（cm、小数第一位まで）"},
#  "エラー":"数値でない、作る寸法が 0 以下、収縮率が 0 以下または 100 以上の時は ValueError"}
def fired_size_cm(made_cm, shrink_rate):
    _check_number(made_cm, "作る寸法")
    _check_number(shrink_rate, "収縮率")
    if made_cm <= 0:
        raise ValueError("作る寸法は 0 より大きい値で指定してください")
    if not 0 < shrink_rate < _PERCENT:
        raise ValueError("収縮率は 0 より大きく 100 未満で指定してください")

    # 収縮で残る割合を作る寸法に掛ける
    remain = 1.0 - shrink_rate / _PERCENT
    return round(made_cm * remain, 1)
