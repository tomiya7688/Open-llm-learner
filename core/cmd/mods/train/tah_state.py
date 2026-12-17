# TAH の推論時の状態（層ごとの値）を一生成分保持する入れ物。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: layer_index は 0 以上の整数のみ許し、bool・文字列・負の値はすべて ValueError にする（利用者向けの指定どおり）
# 判断: 値は加工せずそのまま保持する（コピーはしない）。None を put した時は保持数に数える
# 判断: 取り出しで無い層は None を返す（KeyError にしない）

# {"責務":{"_check_index":"層の番号が 0 以上の整数か確かめる"},
#  "引数":{"layer_index":"確かめる層の番号"},
#  "戻り値":"なし（不正なら ValueError を投げる）",
#  "エラー":{"ValueError":"整数でない時（bool を含む）、0 未満の時"}}
def _check_index(layer_index):
    if not isinstance(layer_index, int) or isinstance(layer_index, bool):
        raise ValueError("layer_index は 0 以上の整数で指定してください")
    if layer_index < 0:
        raise ValueError("layer_index は 0 以上の整数で指定してください")


# {"責務":{"TahState":"推論の 1 生成ぶんの層ごとの状態を保持する"},
#  "フィールド":{"_values":"層の番号から値への辞書"},
#  "補足":["生成ごとに新しい TahState を作り、生成が終わったら reset で捨てる想定"]}
class TahState:

    # {"責務":{"__init__":"空の状態を作る"},
    #  "処理":["層の値を入れる空の辞書を作る"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"なし"}
    def __init__(self):
        self._values = {}

    # {"責務":{"put":"層の番号に値を保持する（同じ番号は上書き）"},
    #  "処理":["層の番号を確かめる","辞書に値を入れる"],
    #  "引数":{"layer_index":"層の番号（0 以上の整数）","value":"保持する値"},
    #  "戻り値":"なし",
    #  "副作用":"保持している値を更新する",
    #  "エラー":{"ValueError":"layer_index が 0 以上の整数でない時"}}
    def put(self, layer_index, value):
        _check_index(layer_index)
        self._values[layer_index] = value

    # {"責務":{"get":"層の番号に保持した値を取り出す"},
    #  "処理":["層の番号を確かめる","辞書から値を取り出し、無ければ None を返す"],
    #  "引数":{"layer_index":"層の番号（0 以上の整数）"},
    #  "戻り値":"保持している値（無ければ None）",
    #  "副作用":"なし",
    #  "エラー":{"ValueError":"layer_index が 0 以上の整数でない時"}}
    def get(self, layer_index):
        _check_index(layer_index)
        return self._values.get(layer_index)

    # {"責務":{"reset":"保持しているすべての値を破棄する"},
    #  "処理":["辞書を空にする"],
    #  "引数":{},
    #  "戻り値":"なし",
    #  "副作用":"すべての保持値を消す"}
    def reset(self):
        self._values.clear()

    # {"責務":{"size":"保持している層の数を返す"},
    #  "処理":["辞書の件数を返す"],
    #  "引数":{},
    #  "戻り値":"保持している層の数（0 以上の整数）",
    #  "副作用":"なし"}
    def size(self):
        return len(self._values)
