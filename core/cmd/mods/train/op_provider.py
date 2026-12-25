# 基本演算プロバイダ（OpRegistry）。
# 入出力の型名を持つ基本演算を登録し、型の連結を検査してから順に実行する。
# I/O は行わない純粋なモジュール。

# {"責務":"演算名と入出力型名と関数を登録・参照する","処理":["名前と型名と関数の妥当性を検証する","名前の重複を禁止する","登録内容を辞書として保持する"],"引数":{"なし":"コンストラクタは引数を取らない"},"戻り値":"空のレジストリ","エラー":"なし"}
class OpRegistry:
    def __init__(self):
        # 演算名をキーに、演算の定義辞書を保持する内部辞書
        self._ops = {}

    # {"責務":"基本演算を1件登録する","処理":["name・in_type・out_type の型と空でないことを検証する","fn が呼び出し可能かを検証する","名前の重複を確認する","定義を内部辞書へ保存する"],"引数":{"name":"演算名（空でない文字列）","in_type":"入力型名（空でない文字列）","out_type":"出力型名（空でない文字列）","fn":"呼び出し可能な演算関数"},"戻り値":"なし","エラー":"引数が不正、または名前が登録済みの時 ValueError"}
    def register(self, name, in_type, out_type, fn):
        if not isinstance(name, str) or not name:
            raise ValueError("演算名は空でない文字列で指定してください。")
        if not isinstance(in_type, str) or not in_type:
            raise ValueError("入力型名は空でない文字列で指定してください。")
        if not isinstance(out_type, str) or not out_type:
            raise ValueError("出力型名は空でない文字列で指定してください。")
        if not callable(fn):
            raise ValueError("演算関数は呼び出し可能なものを指定してください。")
        if name in self._ops:
            raise ValueError(f"演算名が既に登録されています: {name}")
        self._ops[name] = {
            "name": name,
            "in_type": in_type,
            "out_type": out_type,
            "fn": fn,
        }

    # {"責務":"登録済みの演算定義を名前で取得する","処理":["内部辞書から名前を探す","見つからない時は日本語のKeyErrorを送出する"],"引数":{"name":"演算名"},"戻り値":"name・in_type・out_type・fn を持つ辞書","エラー":"未登録の名前の時 KeyError"}
    def get(self, name):
        if name not in self._ops:
            raise KeyError(f"未登録の演算名です: {name}")
        return self._ops[name]

    # {"責務":"演算名の並びが型的に連結可能かを検査する","処理":["names が空でないリストであることを確認する","未登録の名前を日本語のメッセージにする","隣接する既知の演算の out_type と in_type の一致を確認する","不一致を日本語のメッセージにする"],"引数":{"names":"演算名のリスト"},"戻り値":"問題の日本語メッセージのリスト。連結が正しい時は空リスト","エラー":"names が空、またはリストでない時 ValueError"}
    def check_chain(self, names):
        if not isinstance(names, list) or not names:
            raise ValueError("連結する演算名は空でないリストで指定してください。")
        errors = []
        for name in names:
            if name not in self._ops:
                errors.append(f"未登録の演算名です: {name}")
        # 隣接ペアのうち両方が登録済みのものだけ型を比較する
        for i in range(len(names) - 1):
            left, right = names[i], names[i + 1]
            if left not in self._ops or right not in self._ops:
                continue
            out_t = self._ops[left]["out_type"]
            in_t = self._ops[right]["in_type"]
            if out_t != in_t:
                errors.append(
                    f"型が一致しません: {left} の出力 {out_t} と {right} の入力 {in_t}"
                )
        return errors

    # {"責務":"演算の連結を検査してから順に適用する","処理":["check_chain で連結を検査する","問題があれば全メッセージを連結して ValueError にする","問題がなければ先頭から順に fn を適用する"],"引数":{"names":"演算名のリスト","value":"最初の演算に渡す入力値"},"戻り値":"最後の演算の結果","エラー":"連結の検査に失敗した時 ValueError、names が空の時も ValueError"}
    def run_chain(self, names, value):
        errors = self.check_chain(names)
        if errors:
            raise ValueError("; ".join(errors))
        result = value
        for name in names:
            # 登録済みであることは検査済みなので直接 fn を取り出す
            result = self._ops[name]["fn"](result)
        return result

    # {"責務":"登録済みの演算名を並べて返す","処理":["登録済みの名前を集める","昇順に並べて返す"],"引数":{"なし":"引数は取らない"},"戻り値":"ソート済みの演算名のリスト","エラー":"なし"}
    def names(self):
        return sorted(self._ops.keys())


# {"責務":"テスト用の基本演算を3件登録した既定のレジストリを作る","処理":["空の OpRegistry を作る","split（text→tokens）を登録する","count（tokens→number）を登録する","double（number→number）を登録する"],"引数":{"なし":"引数は取らない"},"戻り値":"3件の演算を登録した OpRegistry","エラー":"なし"}
def make_default_registry():
    registry = OpRegistry()
    # 空白で区切って単語のリストにする
    registry.register("split", "text", "tokens", str.split)
    # トークン数を数える
    registry.register("count", "tokens", "number", len)
    # 数を2倍にする
    registry.register("double", "number", "number", lambda x: x * 2)
    return registry
