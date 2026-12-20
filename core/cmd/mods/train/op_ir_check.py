# 演算の中間表現（IR）の形と順序を検査する（純粋関数。外部への通信・ファイル操作・画面への出力は行わない）。
# {"責務":{"module":"演算の中間表現（op の列）の形・型・順序・重複 output を検査し、結果を辞書で返す"},
#  "処理":["_check_op_shape: 1 つの op の name・output・inputs・shape の形と型を確かめる","check_ir: 各 op を順に検査し、入力が前の output か外部入力かを確かめる"],
#  "補足":"外部入力は、どの op の output にもなっていない名前とする。後ろの op の output を前の op が入力にしている場合は順序の誤りとして扱う。"}


# {"責務":{"_is_nonempty_str":"値が空でない文字列かを判定する"},
#  "処理":["値が str かを確かめる","前後の空白を除いて空でないかを確かめる"],
#  "引数":{"value":"判定する値"},
#  "戻り値":{"bool":"空でない文字列なら True"},
#  "副作用":"なし",
#  "エラー":"例外は出さない"}
def _is_nonempty_str(value):
    return isinstance(value, str) and value.strip() != ""


# {"責務":{"_is_valid_shape":"shape が 1 以上の int だけからなる list かを判定する"},
#  "処理":["値が list かを確かめる","各要素が bool でない int で、かつ 1 以上かを確かめる"],
#  "引数":{"shape":"判定する値"},
#  "戻り値":{"bool":"正しい shape なら True"},
#  "副作用":"なし",
#  "エラー":"例外は出さない（bool は int の一種だが不正として扱う）"}
def _is_valid_shape(shape):
    if not isinstance(shape, list):
        return False
    for dim in shape:
        if isinstance(dim, bool) or not isinstance(dim, int) or dim < 1:
            return False
    return True


# {"責務":{"_check_op_shape":"1 つの op の name・output・inputs・shape の形と型を確かめ、不正な点を errors に追加する"},
#  "処理":["op が dict かを確かめる","name と output が空でない文字列かを確かめる","inputs が list で、各要素が文字列かを確かめる","shape が 1 以上の int の list かを確かめる"],
#  "引数":{"index":"op の番号（0 始まり。メッセージに使う）","op":"検査する op の dict"},
#  "戻り値":{"errors":"見つかった不正の説明（日本語の短い文）の list"},
#  "副作用":"なし",
#  "エラー":"例外は出さない。不正は戻り値の errors に入れる"}
def _check_op_shape(index, op):
    errors = []
    # op が dict でなければ、以降の項目は確かめられない
    if not isinstance(op, dict):
        errors.append(f"{index} 番目の演算が辞書ではありません")
        return errors

    if not _is_nonempty_str(op.get("name")):
        errors.append(f"{index} 番目の演算の name が空でない文字列ではありません")
    if not _is_nonempty_str(op.get("output")):
        errors.append(f"{index} 番目の演算の output が空でない文字列ではありません")

    inputs = op.get("inputs")
    if not isinstance(inputs, list):
        errors.append(f"{index} 番目の演算の inputs が list ではありません")
    elif not all(isinstance(name, str) for name in inputs):
        errors.append(f"{index} 番目の演算の inputs に文字列でない要素があります")

    if not _is_valid_shape(op.get("shape")):
        errors.append(f"{index} 番目の演算の shape が 1 以上の int だけの list ではありません")
    return errors


# {"責務":{"check_ir":"演算の中間表現（op の列）の形・型・順序・重複 output を検査する"},
#  "処理":["引数が list かを確かめ、違えば ValueError にする","各 op の形と型を検査する","全 op の output を集め、後ろで定義される名前の入力を順序の誤りとして記録する","同じ output 名が 2 回出たら重複として記録する"],
#  "引数":{"ops":"演算の list。各要素は {\"name\": str, \"inputs\": [str], \"output\": str, \"shape\": [int]} の dict"},
#  "戻り値":{"ok":"不正が一つもなければ True","errors":"不正の説明（日本語の短い文）の list。正しければ空の list"},
#  "副作用":"なし（引数の list や dict を書き換えない）",
#  "エラー":"ops が list でない時だけ ValueError。それ以外の不正は errors に入れて ok を False にする"}
def check_ir(ops):
    if not isinstance(ops, list):
        raise ValueError("ops は list で指定してください")

    errors = []

    # 全 op の output を先に集め、後ろで定義される名前と外部入力を区別できるようにする
    all_outputs = set()
    for op in ops:
        if isinstance(op, dict) and _is_nonempty_str(op.get("output")):
            all_outputs.add(op["output"])

    # ここまでに定義された output の集合（順序の確認と重複の確認に使う）
    seen_outputs = set()
    for index, op in enumerate(ops):
        errors.extend(_check_op_shape(index, op))
        if not isinstance(op, dict):
            continue

        # 入力は、前の op の output か、どの output にもない外部入力でなければならない
        inputs = op.get("inputs")
        if isinstance(inputs, list):
            for name in inputs:
                if not isinstance(name, str):
                    continue
                if name in seen_outputs or name not in all_outputs:
                    continue
                errors.append(f"{index} 番目の演算の入力 {name} は、後ろで定義されているため順序が不正です")

        # 同じ output 名が二回出たら不正とする
        output = op.get("output")
        if _is_nonempty_str(output):
            if output in seen_outputs:
                errors.append(f"{index} 番目の演算の output {output} が重複しています")
            seen_outputs.add(output)

    return {"ok": len(errors) == 0, "errors": errors}
