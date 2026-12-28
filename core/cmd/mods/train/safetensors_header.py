"""Safetensors の先頭ヘッダを検査し、テンソルの一覧を返すモジュールです。

標準ライブラリのみを使います。ファイルの読み込みやテンソルのデータ部の読み込みは行いません。
呼び出し元がバイト列を渡し、このモジュールはその形式だけを確かめます。
"""

import json

# 対応する dtype の一覧です。これ以外の dtype は ValueError にします。
ALLOWED_DTYPES = ("F16", "BF16", "F32", "F64", "I8", "I16", "I32", "I64", "U8", "BOOL")

# ヘッダ長を表す先頭部分のバイト数です。リトルエンディアンの uint64 です。
LENGTH_FIELD_SIZE = 8

# ヘッダの最小長です。空の JSON オブジェクト "{}" の 2 バイトを下限にします。
MIN_HEADER_SIZE = 2

# メタデータを表すキーです。テンソルではないので一覧には入れません。
METADATA_KEY = "__metadata__"


# {"責務":"整数値であることを判定する","処理":["bool を除く int かを返す"],"引数":{"value":"判定する値"},"戻り値":"int かつ bool でないなら True","エラー":"なし"}
def _is_int(value):
    # bool は int の下位型なので、真偽値を整数として通さないように除きます。
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":"ヘッダ内の 1 テンソルの定義を検査して整える","処理":["定義がオブジェクトか確認する","dtype・shape・data_offsets の有無と型を確認する","offsets の範囲をデータ部の長さと照らす","テンソルの辞書を作る"],"引数":{"name":"テンソル名","info":"テンソルの定義（JSON の値）","payload_size":"ヘッダの後ろにあるデータ部のバイト数"},"戻り値":"name・dtype・shape・start・end を持つ dict","エラー":"定義の欠落・型の誤り・範囲外の時に ValueError"}
def _parse_tensor(name, info, payload_size):
    # 定義がオブジェクトでなければ、テンソルとして読めません。
    if not isinstance(info, dict):
        raise ValueError(f"テンソル {name} の定義はオブジェクトである必要があります。")

    # 必要な 3 つの項目が揃っているかを確認します。
    for key in ("dtype", "shape", "data_offsets"):
        if key not in info:
            raise ValueError(f"テンソル {name} に {key} がありません。")

    # dtype は文字列で、対応する一覧に含まれている必要があります。
    dtype = info["dtype"]
    if not isinstance(dtype, str) or dtype not in ALLOWED_DTYPES:
        raise ValueError(f"テンソル {name} の dtype が対応していません: {dtype!r}")

    # shape は 0 以上の整数の並びです。空の並びはスカラーとして扱います。
    shape = info["shape"]
    if not isinstance(shape, list) or not all(_is_int(d) and d >= 0 for d in shape):
        raise ValueError(f"テンソル {name} の shape は 0 以上の整数の配列である必要があります。")

    # data_offsets は [start, end] の 2 つの整数です。
    offsets = info["data_offsets"]
    if not isinstance(offsets, list) or len(offsets) != 2:
        raise ValueError(f"テンソル {name} の data_offsets は 2 つの要素の配列である必要があります。")
    if not all(_is_int(v) for v in offsets):
        raise ValueError(f"テンソル {name} の data_offsets は整数である必要があります。")
    start, end = offsets

    # 開始は 0 以上で、終了より前でなければなりません。
    if start < 0 or start > end:
        raise ValueError(f"テンソル {name} の data_offsets が正しい範囲ではありません: [{start}, {end}]")

    # 終了はデータ部の長さを超えてはなりません。
    if end > payload_size:
        raise ValueError(
            f"テンソル {name} の終了位置 {end} がデータ部の長さ {payload_size} を超えています。"
        )

    return {"name": name, "dtype": dtype, "shape": list(shape), "start": start, "end": end}


# {"責務":"Safetensors のバイト列の先頭ヘッダを検査し、テンソルの一覧を返す","処理":["入力が bytes か確認する","先頭 8 バイトのヘッダ長 N を読み N の範囲を確かめる","N バイトを UTF-8 の JSON として読みオブジェクトか確認する","__metadata__ 以外の各キーをテンソルとして検査する","テンソルの一覧と件数を返す"],"引数":{"data":"Safetensors ファイルの先頭から取り出したバイト列（ヘッダとデータ部を含んでよい）"},"戻り値":"tensors（name・dtype・shape・start・end の dict の配列）と count（件数）を持つ dict","エラー":"型の誤り・ヘッダ長の誤り・UTF-8 や JSON の誤り・テンソル定義の誤りの時に ValueError（日本語）"}
def parse_header(data):
    # 入力がバイト列でなければ、ヘッダを読めません。
    if not isinstance(data, (bytes, bytearray)):
        raise ValueError("data は bytes で指定してください。")

    # 先頭 8 バイトが無ければ、ヘッダ長を読めません。
    if len(data) < LENGTH_FIELD_SIZE:
        raise ValueError("ヘッダ長を読むには 8 バイト以上が必要です。")

    # ヘッダ長はリトルエンディアンの uint64 です。
    header_size = int.from_bytes(bytes(data[:LENGTH_FIELD_SIZE]), "little")
    if header_size < MIN_HEADER_SIZE:
        raise ValueError(f"ヘッダ長 {header_size} は {MIN_HEADER_SIZE} 以上である必要があります。")

    # ヘッダの後ろのデータ部の長さを求めます。ヘッダが入る長さが必要です。
    body_end = LENGTH_FIELD_SIZE + header_size
    if len(data) < body_end:
        raise ValueError(
            f"ヘッダ長 {header_size} に対して入力が短すぎます（必要 {body_end} バイト以上）。"
        )
    payload_size = len(data) - body_end

    # ヘッダは UTF-8 の JSON として読みます。
    try:
        text = bytes(data[LENGTH_FIELD_SIZE:body_end]).decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("ヘッダが UTF-8 ではありません。")
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError("ヘッダの JSON を読めません。")

    # ヘッダの最上位はオブジェクトである必要があります。
    if not isinstance(obj, dict):
        raise ValueError("ヘッダの JSON はオブジェクトである必要があります。")

    # __metadata__ 以外の各キーをテンソルとして検査し、順序を保って並べます。
    tensors = []
    for name, info in obj.items():
        if name == METADATA_KEY:
            continue
        tensors.append(_parse_tensor(name, info, payload_size))

    return {"tensors": tensors, "count": len(tensors)}
