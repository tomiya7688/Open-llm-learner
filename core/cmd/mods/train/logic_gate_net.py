"""論理ゲートネットワーク（Logic Gate Network）の最小実装。

標準ライブラリのみを使う。入力は 0/1 の整数、各層のゲートは前層の 2 本の配線を読む。
配線は build(seed) で決まり、同じ seed なら常に同じ配線になる。
"""

import random

# 0/1 の整数を受け取り 0/1 を返すゲート関数の一覧。
GATES = {
    "AND": lambda a, b: a & b,
    "OR": lambda a, b: a | b,
    "XOR": lambda a, b: a ^ b,
    "NAND": lambda a, b: 1 - (a & b),
    "NOR": lambda a, b: 1 - (a | b),
    "A": lambda a, b: a,
}


# {"責務":"0/1 の整数であることを確認する","処理":["bool を拒否する","int 以外を拒否する","0 と 1 以外を拒否する"],"引数":{"value":"検査する値","name":"エラー文に出す名前"},"戻り値":"なし（不正なら ValueError）","エラー":"bool・非 int・0/1 以外の値で ValueError"}
def _check_bit(value, name):
    # bool は int の部分型なので、先に明示的に拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は 0 か 1 の int である必要があります: {value!r}")
    if value not in (0, 1):
        raise ValueError(f"{name} は 0 か 1 である必要があります: {value!r}")


# {"責務":"論理ゲートネットワークの層構成と固定配線を保持し、順伝播を行う","処理":["build で seed 付きの乱数から配線を決める","forward で層を順に評価する","count_gates でゲート総数を返す"],"引数":{"n_inputs":"入力ビット数","layers":"層ごとのゲート名リスト"},"戻り値":"なし（インスタンス生成）","エラー":"build の検証で ValueError、未 build の forward で RuntimeError"}
class LogicGateNet:
    def __init__(self, n_inputs, layers):
        # 検証は build で行う。ここでは値を保存するだけにする
        self.n_inputs = n_inputs
        # 外部のリストを書き換えられないように、各層をコピーして保持する
        self.layers = [list(layer) if isinstance(layer, list) else layer for layer in layers] if isinstance(layers, list) else layers
        # 注: 型の検証は build で行う（layers が不正な型でも __init__ は失敗させない）
        # 配線は build で決まる。未 build の間は None のまま
        self._wiring = None

    # {"責務":"seed から決まる固定配線を作成する","処理":["入力と層の構成を検証する","各ゲートに前層の 2 つの出力番号を乱数で割り当てる"],"引数":{"seed":"配線を決める乱数の種"},"戻り値":"なし（内部に配線を保持）","エラー":"n_inputs が 1 未満、layers が空、層が空、未知のゲート名で ValueError"}
    def build(self, seed):
        # 入力数と層構成の検証
        if not isinstance(self.n_inputs, int) or isinstance(self.n_inputs, bool) or self.n_inputs < 1:
            raise ValueError("n_inputs は 1 以上の整数である必要があります")
        if not isinstance(self.layers, list) or len(self.layers) == 0:
            raise ValueError("layers は 1 層以上のリストである必要があります")
        for k, layer in enumerate(self.layers):
            if not isinstance(layer, list) or len(layer) == 0:
                raise ValueError(f"層 {k} が空です。各層には 1 つ以上のゲートが必要です")
            for name in layer:
                if name not in GATES:
                    raise ValueError(f"未知のゲート名です: {name!r}")

        # 乱数は seed から作るので、同じ seed なら同じ配線になる
        rng = random.Random(seed)
        wiring = []
        prev_width = self.n_inputs
        for layer in self.layers:
            # 各ゲートは前層の出力（または入力）から 2 本を選ぶ
            layer_wiring = []
            for _ in layer:
                a = rng.randrange(prev_width)
                b = rng.randrange(prev_width)
                layer_wiring.append((a, b))
            wiring.append(layer_wiring)
            prev_width = len(layer)
        self._wiring = wiring

    # {"責務":"入力ビット列を配線に従って各層に流し、最終層の出力を返す","処理":["build 済みかを確認する","入力の長さと値を検査する","層ごとにゲートを評価して次の層の入力にする"],"引数":{"bits":"n_inputs 個の 0/1 の int のリスト"},"戻り値":"最終層の各ゲートの出力（0/1 の int のリスト）","エラー":"未 build で RuntimeError、入力が不正なら ValueError"}
    def forward(self, bits):
        if self._wiring is None:
            raise RuntimeError("build を呼んでから forward を実行してください")
        if not isinstance(bits, (list, tuple)):
            raise ValueError("bits はリストである必要があります")
        if len(bits) != self.n_inputs:
            raise ValueError(f"bits の長さは {self.n_inputs} である必要があります: {len(bits)}")
        for i, value in enumerate(bits):
            _check_bit(value, f"bits[{i}]")

        # 現在の層の出力。最初は入力そのもの
        wires = list(bits)
        for layer, layer_wiring in zip(self.layers, self._wiring):
            outputs = []
            for name, (a, b) in zip(layer, layer_wiring):
                outputs.append(GATES[name](wires[a], wires[b]))
            wires = outputs
        return wires

    # {"責務":"ネットワーク全体のゲート数を数える","処理":["各層のゲート数を合計する"],"引数":{},"戻り値":"ゲートの総数（int）","エラー":"なし"}
    def count_gates(self):
        return sum(len(layer) for layer in self.layers)


# {"責務":"seed ごとに作ったネットの正解率を比べ、最良の seed を選ぶ","処理":["samples と seeds の空を検査する","seed ごとに net_factory で網を作り正解率を求める","同点は先に出た seed を採用する"],"引数":{"samples":"(bits, target) の組のリスト","net_factory":"seed を受け取り build 済みの LogicGateNet を返す関数","seeds":"試す seed のリスト"},"戻り値":"best_seed と accuracy を持つ辞書","エラー":"samples または seeds が空なら ValueError"}
def fit_by_search(samples, net_factory, seeds):
    if not samples:
        raise ValueError("samples は 1 件以上必要です")
    if not seeds:
        raise ValueError("seeds は 1 件以上必要です")

    best_seed = None
    best_accuracy = -1.0
    for seed in seeds:
        net = net_factory(seed)
        accuracy = truth_table_accuracy(net, samples)
        # 厳密に大きい時だけ更新するので、同点は先の seed が残る
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_seed = seed
    return {"best_seed": best_seed, "accuracy": best_accuracy}


# {"責務":"ネットの出力 output[0] が目標値と一致する割合を求める","処理":["samples が空でないか確認する","各サンプルの順伝播結果の先頭と target を比べる","一致数を件数で割る"],"引数":{"net":"build 済みの LogicGateNet","samples":"(bits, target) の組のリスト"},"戻り値":"正解率（0.0 から 1.0 の float）","エラー":"samples が空なら ValueError、forward の入力が不正なら ValueError"}
def truth_table_accuracy(net, samples):
    if not samples:
        raise ValueError("samples は 1 件以上必要です")
    correct = 0
    for bits, target in samples:
        output = net.forward(bits)
        if output[0] == target:
            correct += 1
    return correct / len(samples)
