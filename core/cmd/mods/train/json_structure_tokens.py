#!/usr/bin/env python3
# JSON の値から構造記号（{ } [ ] : ,）の列だけを取り出す純粋な関数。外部接続・ファイル入出力は行わない。
# 判断: キーや文字列・数値などの値は記号に含めず、オブジェクトのキーと値の区切りは「:」、要素の区切りは「,」とする。
# {"責務":{"module":"JSON の値から構造記号だけを順番どおりに取り出す"},"補足":["出力は記号の文字列の列と個数の辞書"]}


# {"責務":{"_check_scalar":"JSON のスカラー値として有効かを検査する"},"処理":["str・bool・int・None は通す","float は NaN と無限大を拒否する","それ以外の型は拒否する"],"引数":{"value":"検査する値"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"JSON で扱えない型、または NaN・無限大の時"},"補足":["json_depth_stats と同じ規則で、内部専用の検査"]}
def _check_scalar(value):
    # 文字列・真偽値・整数・null は JSON の値としてそのまま通す
    if value is None or isinstance(value, (bool, str, int)):
        return
    # 実数は NaN と無限大を拒否する
    if isinstance(value, float):
        # NaN と無限大は値が自分と等しくない、または大きさが有限でない
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError("NaN と無限大は JSON の値として扱えません")
        return
    raise ValueError(f"JSON で扱えない型です: {type(value).__name__}")


# {"責務":{"json_structure_tokens":"JSON の値を順に走査し、構造記号の列を作る"},"処理":["積みで根から順に走査し、配列とオブジェクトの開始記号を出す","オブジェクトは各項目の前に区切り「,」（2 項目目以降）と「:」を出す","配列は要素の間に「,」を出す","終了記号で閉じ、スカラーは記号を出さずに検査だけする"],"引数":{"value":"調べる JSON の値（dict・list・str・bool・int・float・None）"},"戻り値":{"記号":"構造記号の文字列の列（順番どおり）","個数":"記号の総数（整数）"},"副作用":{},"エラー":{"ValueError":"キーが文字列でない、または JSON で扱えない値を含む時"},"補足":["空の配列は [ と ] の二つ、空のオブジェクトは { と } の二つになる"]}
def json_structure_tokens(value):
    tokens = []
    # 積みには「記号を出す」命令（文字列）と「値を調べる」命令（値）を入れる
    stack = [("visit", value)]
    while stack:
        kind, payload = stack.pop()
        # 記号を出す命令は、そのまま列に加える
        if kind == "emit":
            tokens.append(payload)
            continue
        node = payload
        # オブジェクトは、開始記号・項目ごとの「:」と「,」・終了記号の順に命令を並べる
        if isinstance(node, dict):
            actions = [("emit", "{")]
            for index, (key, child) in enumerate(node.items()):
                if not isinstance(key, str):
                    raise ValueError("オブジェクトのキーは文字列で指定してください")
                # 2 項目目以降は、前の項目との区切りを先に出す
                if index > 0:
                    actions.append(("emit", ","))
                actions.append(("emit", ":"))
                actions.append(("visit", child))
            actions.append(("emit", "}"))
        # 配列は、開始記号・要素の間の「,」・終了記号の順に命令を並べる
        elif isinstance(node, list):
            actions = [("emit", "[")]
            for index, child in enumerate(node):
                if index > 0:
                    actions.append(("emit", ","))
                actions.append(("visit", child))
            actions.append(("emit", "]"))
        # スカラーは記号を出さず、検査だけする
        else:
            _check_scalar(node)
            continue
        # 先頭の命令が先に処理されるよう、逆順で積む
        stack.extend(reversed(actions))
    return {"記号": tokens, "個数": len(tokens)}
