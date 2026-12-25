"""手法（Method Provider）の登録簿と、端子の型検査を行う純粋な関数群です。

標準ライブラリだけを使い、ファイルの読み書き・手法の読み込み・手法の実行は行いません。
契約（contract）は値（データ）として扱います。
"""

# 端子に使える型の一覧です。ここにない型は契約として拒否します。
TYPES = ("text", "tokens", "vector", "score", "file")


# {"責務":{"_check_type":"端子の型が許される型の一つかを検査する"}, "処理":["型が文字列で、TYPES に含まれるかを確かめる"], "引数":{"type_name":"検査する型の名前","where":"エラー文に出す場所の説明"}, "戻り値":"なし", "副作用":"なし", "エラー":"許されない型の時は ValueError（日本語）"}
def _check_type(type_name, where):
    # 文字列でない値や一覧にない名前は、どちらも同じ理由で拒否します。
    if not isinstance(type_name, str) or type_name not in TYPES:
        raise ValueError(f"{where} の型が不正です: {type_name!r}（使える型: {', '.join(TYPES)}）")


# {"責務":{"_check_ports":"端子の辞書（名前から型）を検査し、新しい辞書にコピーして返す"}, "処理":["端子の辞書であるかを確かめる","各端子の名前が空でない文字列かを確かめる","各端子の型を _check_type で検査する","新しい辞書にコピーして返す"], "引数":{"ports":"端子の辞書（名前から型）","side":"inputs か outputs の表示名"}, "戻り値":"検査を通った端子の新しい辞書", "副作用":"なし（引数の辞書は変更しない）", "エラー":"辞書でない、名前が不正、型が不正な時は ValueError（日本語）"}
def _check_ports(ports, side):
    if not isinstance(ports, dict):
        raise ValueError(f"{side} は辞書（端子名から型）で指定してください")
    copied = {}
    for port_name, type_name in ports.items():
        if not isinstance(port_name, str) or port_name == "":
            raise ValueError(f"{side} の端子名は空でない文字列で指定してください")
        _check_type(type_name, f"{side}.{port_name}")
        copied[port_name] = type_name
    return copied


# {"責務":{"_check_contract":"契約（inputs と outputs）の形と中身を検査し、新しい契約を返す"}, "処理":["契約が辞書かを確かめる","inputs と outputs の両方があるかを確かめる","両方の端子を _check_ports で検査する"], "引数":{"contract":"契約の辞書 {\"inputs\": {...}, \"outputs\": {...}}"}, "戻り値":"検査を通った契約の新しい辞書", "副作用":"なし", "エラー":"形や型が不正な時は ValueError（日本語）"}
def _check_contract(contract):
    if not isinstance(contract, dict):
        raise ValueError("契約は辞書（inputs と outputs）で指定してください")
    missing = [key for key in ("inputs", "outputs") if key not in contract]
    if missing:
        raise ValueError(f"契約に必要な項目がありません: {', '.join(missing)}")
    return {
        "inputs": _check_ports(contract["inputs"], "inputs"),
        "outputs": _check_ports(contract["outputs"], "outputs"),
    }


# {"責務":{"register":"手法の契約を登録した新しい登録簿を作る。元の登録簿は変更しない"}, "処理":["名前が空でない文字列かを確かめる","名前が登録簿に無いかを確かめる","契約を検査してコピーする","元の登録簿をコピーして名前を追加し、新しい登録簿を返す"], "引数":{"registry":"登録簿（名前から契約）","name":"手法の名前","contract":"契約 {\"inputs\": {端子: 型}, \"outputs\": {端子: 型}}"}, "戻り値":"手法を追加した新しい登録簿の辞書", "副作用":"なし（引数の登録簿は変更しない）", "エラー":"名前の重複、名前や契約の不正は ValueError（日本語）"}
def register(registry, name, contract):
    if not isinstance(registry, dict):
        raise ValueError("登録簿は辞書で指定してください")
    if not isinstance(name, str) or name == "":
        raise ValueError("手法の名前は空でない文字列で指定してください")
    if name in registry:
        raise ValueError(f"同じ名前の手法が既に登録されています: {name}")
    checked = _check_contract(contract)
    # 元の登録簿を変えないように、要素を含めてコピーします。
    new_registry = {key: value for key, value in registry.items()}
    new_registry[name] = checked
    return new_registry


# {"責務":{"check_connection":"一つの接続（送り元の出力端子と受け手の入力端子）の型が合うかを調べる"}, "処理":["送り元と受け手の手法が登録簿にあるかを確かめる","送り元の出力端子と受け手の入力端子が存在するかを確かめる","型が同じかを比べる","結果を ok と reason の辞書にする"], "引数":{"registry":"登録簿","src":"送り元の手法名","src_port":"送り元の出力端子名","dst":"受け手の手法名","dst_port":"受け手の入力端子名"}, "戻り値":"{\"ok\": 真偽値, \"reason\": 日本語の理由}", "副作用":"なし", "エラー":"不一致や未登録は ok が False の辞書で返す。登録簿が辞書でない時は ValueError（日本語）"}
def check_connection(registry, src, src_port, dst, dst_port):
    if not isinstance(registry, dict):
        raise ValueError("登録簿は辞書で指定してください")
    # 未登録の手法は接続できないので、先に名前を確かめます。
    for label, name in (("送り元", src), ("受け手", dst)):
        if name not in registry:
            return {"ok": False, "reason": f"{label}の手法が登録されていません: {name}"}
    src_outputs = registry[src]["outputs"]
    dst_inputs = registry[dst]["inputs"]
    if src_port not in src_outputs:
        return {"ok": False, "reason": f"送り元 {src} に出力端子 {src_port} がありません"}
    if dst_port not in dst_inputs:
        return {"ok": False, "reason": f"受け手 {dst} に入力端子 {dst_port} がありません"}
    out_type = src_outputs[src_port]
    in_type = dst_inputs[dst_port]
    # 型が完全に同じ時だけ接続を認めます。暗黙の変換はしません。
    if out_type != in_type:
        return {"ok": False, "reason": f"型が一致しません: {src}.{src_port}（{out_type}）→ {dst}.{dst_port}（{in_type}）"}
    return {"ok": True, "reason": "接続できます"}


# {"責務":{"check_flow":"接続の列（flow）をすべて調べ、問題の一覧を返す"}, "処理":["flow が列かを確かめる","各接続が from、from_port、to、to_port を持つかを確かめる","各接続を check_connection で調べる","問題があった接続の理由を集める"], "引数":{"registry":"登録簿","flow":"接続の列。各要素は {\"from\", \"from_port\", \"to\", \"to_port\"} の辞書"}, "戻り値":"{\"ok\": 問題が無ければ真, \"problems\": [日本語の理由の列]}", "副作用":"なし", "エラー":"flow が列でない、項目が不足する、要素が辞書でない時は ValueError（日本語）"}
def check_flow(registry, flow):
    if not isinstance(flow, list):
        raise ValueError("flow は列（list）で指定してください")
    required = ("from", "from_port", "to", "to_port")
    problems = []
    for index, edge in enumerate(flow):
        if not isinstance(edge, dict):
            raise ValueError(f"flow の {index} 番目は辞書で指定してください")
        missing = [key for key in required if key not in edge]
        if missing:
            raise ValueError(f"flow の {index} 番目に必要な項目がありません: {', '.join(missing)}")
        result = check_connection(registry, edge["from"], edge["from_port"], edge["to"], edge["to_port"])
        if not result["ok"]:
            problems.append(result["reason"])
    return {"ok": len(problems) == 0, "problems": problems}
