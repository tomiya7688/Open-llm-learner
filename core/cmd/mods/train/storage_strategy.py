# 再計算か保存かを選ぶ（R04・#169、設計書 17.4）。読込時間と再計算時間を比べて保存方法を返す。
# 外部への通信・ファイルの読み書き・時刻の取得は行わない（同じ入力なら同じ結果になるようにする）。
# {"責務":{"module":"データの読込時間と再計算時間を比べ、保存か再計算かを決める"},
#  "処理":["_check_number: 数値の型と負の値を確かめる","choose_storage_strategy: 読込時間を求め、再計算時間と比べて結果を返す"],
#  "補足":"読込時間は size_bytes / 1e9 * load_s_per_gb で求める。読込時間が短ければ保存、同じ時間なら保存を選ぶ。"}
import math


# {"責務":{"_check_number":"値が bool でない数値で、0 以上かを確かめる"},
#  "処理":["bool を数値として扱わないよう先に拒否する","int と float 以外は型の誤りとして拒否する","NaN と負の値は値の誤りとして拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数名"},
#  "戻り値":{"なし":"問題が無ければ何も返さない"},
#  "エラー":"型が違えば TypeError、NaN または負の値なら ValueError"}
def _check_number(value, name):
    # bool は int の一種だが、サイズや時間としては意味が無いので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は数値で指定してください")
    # NaN は大小を比べられないので拒否する
    if math.isnan(value):
        raise ValueError(f"{name} は NaN にできません")
    if value < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")


# {"責務":{"choose_storage_strategy":"読込時間と再計算時間を比べ、保存か再計算かを決める"},
#  "処理":["size_bytes・recompute_s・load_s_per_gb を確かめる","読込時間を size_bytes / 1e9 * load_s_per_gb で求める","読込時間が再計算時間より短い、または同じなら store を返す","それ以外は recompute を返す"],
#  "引数":{"size_bytes":"データのサイズ（バイト、0 以上の int）","recompute_s":"再計算にかかる時間（秒、0 以上）","load_s_per_gb":"1GB の読込にかかる時間（秒、0 以上）"},
#  "戻り値":{"str":"\"store\"（保存する）または \"recompute\"（再計算する）"},
#  "フィールド":{"なし":"状態を持たない関数"},
#  "副作用":"無し",
#  "エラー":"size_bytes が int 以外（bool を含む）、または他の引数が数値以外なら TypeError。負の値や NaN なら ValueError",
#  "補足":"size_bytes だけは int に限る。数値の型確認は _check_number に任せる。"}
def choose_storage_strategy(size_bytes: int, recompute_s: float, load_s_per_gb: float) -> str:
    # size_bytes は bool を除く int のみ受け付ける
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise TypeError("size_bytes は int で指定してください")
    _check_number(size_bytes, "size_bytes")
    _check_number(recompute_s, "recompute_s")
    _check_number(load_s_per_gb, "load_s_per_gb")

    # 読込時間 = サイズ(GB) × 1GB あたりの読込秒
    load_s = size_bytes / 1e9 * load_s_per_gb

    # 読込が再計算より速い、または同じ時間なら保存する
    if load_s <= recompute_s:
        return "store"
    return "recompute"
