# MoE の GGUF テンソル名と書き出し計画の検査（U3504）。moe_stack の expert の束ねを、llama.cpp の MoE の名前（ffn_gate_exps など）に対応させた計画を作り、名前と形を検査する。
# 書き出しはせず、ファイルや外部には触れない。標準ライブラリだけを使う。形は moe_stack.stack_experts の出力の shape（[expert 数, 行数, 列数]）と揃える。

# 部位の名前（moe_stack の expert の名前）と、llama.cpp の MoE の名前の対応。gate と up は同じ形、down は転置の形になる
PARTS = (
    ("gate", "ffn_gate_exps"),
    ("up", "ffn_up_exps"),
    ("down", "ffn_down_exps"),
)


# {"責務":"整数の引数を検査する（bool は整数として扱わず、下限より小さい値を拒否する）",
#  "処理":["int 以外（bool を含む）を TypeError で拒否する","下限より小さい値を ValueError で拒否する"],
#  "引数":{"x":"検査する値","name":"エラー文に使う引数名","minimum":"許す最小の値"},
#  "戻り値":{"int":"検査を通った値（そのまま返す）"},
#  "エラー":{"TypeError":"int 以外、または bool の場合","ValueError":"minimum より小さい場合"}}
def _check_int(x, name, minimum):
    # bool は int の一種だが、個数や番号として扱わない
    if isinstance(x, bool) or not isinstance(x, int):
        raise TypeError(f"{name} は int で指定してください")
    if x < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")
    return x


# {"責務":"一層分の MoE の計画（gate・up・down の三つのテンソル）を作る。書き出しはしない",
#  "処理":["layer と expert_count を検査する","部位ごとに llama.cpp の名前（blk.層.ffn_*_exps.weight）を作る","各 expert の入力側の名前（blk.層.ffn.experts.番号.部位.weight）を expert 順に並べる","形は未設定（None）で返し、呼び出し側が stack_experts の shape を入れる"],
#  "引数":{"layer":"層の番号（0 以上の整数）","expert_count":"expert の数（1 以上の整数）"},
#  "戻り値":{"dict":"layer・expert_count・tensors を持つ辞書。tensors は部位ごとの {layer, part, name, sources, shape} の list"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"layer か expert_count が int 以外（bool を含む）の場合","ValueError":"layer が負、expert_count が 0 以下の場合"},
#  "補足":"名前の対応は ffn_gate_exps・ffn_up_exps・ffn_down_exps の三つに限る"}
def expert_tensor_names(layer, expert_count):
    layer = _check_int(layer, "layer", 0)
    expert_count = _check_int(expert_count, "expert_count", 1)
    tensors = []
    for part, gguf_role in PARTS:
        tensors.append({
            "layer": layer,
            "part": part,
            # llama.cpp の名前（一本のテンソル）
            "name": f"blk.{layer}.{gguf_role}.weight",
            # expert ごとの入力側の名前（expert 順）
            "sources": [f"blk.{layer}.ffn.experts.{k}.{part}.weight" for k in range(expert_count)],
            # 形は呼び出し側が stack_experts の shape で埋める
            "shape": None,
        })
    return {"layer": layer, "expert_count": expert_count, "tensors": tensors}


# {"責務":"書き出し計画の名前と形を検査し、問題の一覧を返す（問題が無ければ空の list）",
#  "処理":["plan が辞書で、n_layer と expert_count が正しい整数であることを確かめる（違えば例外）","各テンソルの層・部位・名前が、llama.cpp の期待の名前と一致することを確かめる","同じ名前・同じ入力側の名前の重複を検出する","入力側の名前の数が expert_count と一致し、形の先頭の次元が expert_count と一致することを確かめる","層 0 から n_layer-1 の全ての部位が揃っていることを確かめる","同じ層の gate と up の形が一致し、down が gate の転置（先頭以外の次元を入れ替えた形）であることを確かめる"],
#  "引数":{"plan":"n_layer（層の数）、expert_count、tensors（expert_tensor_names の tensors を層ごとに並べたもの）を持つ辞書"},
#  "戻り値":{"list":"問題を説明する文字列の list。問題が無ければ空の list"},
#  "副作用":"なし（plan を書き換えない）",
#  "エラー":{"TypeError":"plan・n_layer・expert_count・tensors の型が不正な場合","ValueError":"plan が辞書でない、n_layer・expert_count が範囲外の場合"},
#  "補足":"形の期待は、gate と up が [expert 数, ffn, embd]、down が [expert 数, embd, ffn]。問題は例外にせず一覧で返し、全部まとめて報告する"}
def check_plan(plan):
    if not isinstance(plan, dict):
        raise ValueError("plan は辞書で指定してください")
    n_layer = _check_int(plan.get("n_layer"), "n_layer", 1)
    expert_count = _check_int(plan.get("expert_count"), "expert_count", 1)
    tensors = plan.get("tensors")
    if not isinstance(tensors, list):
        raise TypeError("tensors は list で指定してください")

    problems = []
    seen_names = set()
    seen_sources = set()
    # (層, 部位) -> 検査を通った形。gate と up と down の比較に使う
    shapes = {}
    part_gguf = dict(PARTS)

    for idx, t in enumerate(tensors):
        if not isinstance(t, dict):
            problems.append(f"tensors[{idx}] は辞書ではありません")
            continue
        layer = t.get("layer")
        part = t.get("part")
        # 層の範囲と部位の名前を先に確かめる。ここで外れたものは後の比較に進めない
        if isinstance(layer, bool) or not isinstance(layer, int) or not (0 <= layer < n_layer):
            problems.append(f"tensors[{idx}] の層 {layer!r} は 0 から {n_layer - 1} の範囲外です")
            continue
        if not isinstance(part, str) or part not in part_gguf:
            problems.append(f"tensors[{idx}] の部位 {part!r} は未知です")
            continue

        expected = f"blk.{layer}.{part_gguf[part]}.weight"
        name = t.get("name")
        # 名前は文字列だけを比較する（辞書の鍵にできない値を重複判定に入れない）
        if not isinstance(name, str):
            problems.append(f"層 {layer} の名前 {name!r} は文字列ではありません")
            continue
        if name != expected:
            problems.append(f"層 {layer} の名前 {name!r} は {expected!r} と違います")
        if name in seen_names:
            problems.append(f"名前 {name!r} が重複しています")
        seen_names.add(name)

        sources = t.get("sources")
        if not isinstance(sources, list) or len(sources) != expert_count:
            problems.append(f"{name!r} の expert の数が expert_count の {expert_count} と一致しません")
        else:
            for s in sources:
                # 文字列でない入力側の名前は、重複判定の前に問題として報告する
                if not isinstance(s, str):
                    problems.append(f"{name!r} の入力側の名前 {s!r} は文字列ではありません")
                    continue
                if s in seen_sources:
                    problems.append(f"入力側の名前 {s!r} が重複しています")
                seen_sources.add(s)

        shape = t.get("shape")
        if shape is None:
            problems.append(f"{name!r} の形が未設定です")
        elif (not isinstance(shape, list) or len(shape) != 3
              or any(isinstance(d, bool) or not isinstance(d, int) or d < 1 for d in shape)):
            problems.append(f"{name!r} の形 {shape!r} は [expert 数, 行数, 列数] の正の整数ではありません")
        elif shape[0] != expert_count:
            problems.append(f"{name!r} の形の先頭 {shape[0]} が expert_count の {expert_count} と一致しません")
        else:
            shapes[(layer, part)] = shape

    # 欠けた層・部位の検出
    for layer in range(n_layer):
        for part, gguf_role in PARTS:
            expected = f"blk.{layer}.{gguf_role}.weight"
            if expected not in seen_names:
                problems.append(f"層 {layer} の {expected!r} が欠けています")

    # 形の比較。gate と up は同じ形、down は gate の行と列を入れ替えた形
    for layer in range(n_layer):
        gate = shapes.get((layer, "gate"))
        up = shapes.get((layer, "up"))
        down = shapes.get((layer, "down"))
        if gate is not None and up is not None and gate != up:
            problems.append(f"層 {layer} の gate の形 {gate} と up の形 {up} が違います")
        if gate is not None and down is not None and down != [gate[0], gate[2], gate[1]]:
            problems.append(f"層 {layer} の down の形 {down} は gate の転置 {[gate[0], gate[2], gate[1]]} と違います")
    return problems
