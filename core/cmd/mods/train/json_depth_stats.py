#!/usr/bin/env python3
# JSON の値の最大の深さと要素数を数える純粋な関数。外部接続・ファイル入出力は行わない。
# 判断: スカラーの根の深さは 0、配列とオブジェクトは 1 段ごとに 1 増やし、空の配列とオブジェクトも深さ 1 として数える。
# {"責務":{"module":"JSON の値の構造の統計（最大の深さと要素数）を数える"},"補足":["要素数は根を除く、配列の要素とオブジェクトの値の総数"]}
import math


# {"責務":{"_check_scalar":"JSON のスカラー値（文字列・真偽値・整数・実数・null）として有効かを検査する"},"処理":["str・bool・int・None は通す","float は NaN と無限大を拒否する","それ以外の型は拒否する"],"引数":{"value":"検査する値"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"JSON で扱えない型、または NaN・無限大の時"},"補足":["bool は JSON の値として有効なので拒否しない"]}
def _check_scalar(value):
    # 真偽値・文字列・整数・null は JSON の値としてそのまま通す
    if value is None or isinstance(value, (bool, str, int)):
        return
    # 実数は NaN と無限大を JSON で表せないので拒否する
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("NaN と無限大は JSON の値として扱えません")
        return
    raise ValueError(f"JSON で扱えない型です: {type(value).__name__}")


# {"責務":{"json_depth_stats":"JSON の値を走査し、最大の深さと要素数を返す"},"処理":["根から順に、値の種類を検査する","配列とオブジェクトは段数を一つ増やして子を積む","子の数を要素数に加える","積みが空になるまで繰り返し、最大の深さを返す"],"引数":{"value":"調べる JSON の値（dict・list・str・bool・int・float・None）"},"戻り値":{"最大の深さ":"配列・オブジェクトの最大の入れ子の段数（整数）","要素数":"根を除く要素の総数（整数）"},"副作用":{},"エラー":{"ValueError":"キーが文字列でない、または JSON で扱えない値を含む時"},"補足":["再帰を使わず積みで走査するので、深い入れ子でも再帰の上限に当たらない"]}
def json_depth_stats(value):
    max_depth = 0
    count = 0
    # 積みには (値, 根からの配列・オブジェクトの段数) を入れる。根は段数 0
    stack = [(value, 0)]
    while stack:
        node, level = stack.pop()
        # オブジェクトは、キーの型を確かめてから値を子とする
        if isinstance(node, dict):
            for key in node:
                if not isinstance(key, str):
                    raise ValueError("オブジェクトのキーは文字列で指定してください")
            children = list(node.values())
        # 配列は要素を子とする
        elif isinstance(node, list):
            children = node
        # スカラーは検査だけして、深さも要素数も増やさない
        else:
            _check_scalar(node)
            continue
        # 配列・オブジェクトの段数は、根からの段数に 1 を足したもの
        if level + 1 > max_depth:
            max_depth = level + 1
        count += len(children)
        for child in children:
            stack.append((child, level + 1))
    return {"最大の深さ": max_depth, "要素数": count}
