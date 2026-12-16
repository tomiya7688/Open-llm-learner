# 層の連番シャードの書き出し（U5101）。層の名前とテンソルの組を受け取り、推論の順に 1 層 1 シャードで書く。
# 設計上の判断（設計書に値が無いため仮に決める）:
#  - 層のテンソルは、まず 1 層分のバイト列（payload）にしてから、shard_plan の計画どおりに分けて書く。
#    上限で分けた部分は、同じ層の payload を先頭から切ったものになる。
#  - バイト列の形式は、torch が import できれば torch.save（既定）、無ければ標準ライブラリの形式にする。
#    標準ライブラリの形式は、先頭の MAGIC（8 バイト）・長さ（8 バイトのビッグエンディアン）・JSON の目次・値のバイト列の順。
#  - 目次のファイル名は manifest.json とする。
#  - 書き出しの順は、まず writing の目次を置き（途中で止まっても再開できるように）、各シャードを書き、最後に complete の目次を置く。
#  - 層の dtype と shape は記録しない（目次の値は null）。
#  - 各シャードは shard_atomic_write で書き、sha256 は書いた内容から求めて目次に入れる。
# 外部接続・GPU は使わない（torch を使う時も CPU だけで動く）。
# 設計書 docs/design/layer-shards.md の「4. 書き込み」「10 節」に対応する。
import hashlib
import io
import json
import os
import struct

import shard_atomic_write
import shard_manifest
import shard_plan

# 目次のファイル名（設計書の manifest.json）
MANIFEST_NAME = "manifest.json"
# 標準ライブラリ形式の先頭の印（torch 形式と区別するため）
_MAGIC = b"OLLSHD01"
# 標準ライブラリ形式の目次の長さを書く形式（8 バイトのビッグエンディアン）
_HEADER_LEN = struct.Struct(">Q")


# {"責務":{"_has_torch":"torch を import できるかを確かめる"},
#  "戻り値":{"ok":"import できれば True、できなければ False"},
#  "副作用":{"外部接続":"なし","GPU":"使わない"}}
def _has_torch():
    try:
        import torch  # noqa: F401
    except ImportError:
        return False
    return True


# {"責務":{"_check_tensors":"1 層のテンソルの組（名前から値への dict）が空でないか確かめる"},
#  "引数":{"name":"層の名前（エラー文に使う）","tensors":"テンソルの組"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"dict でない、または空の時"}}
def _check_tensors(name, tensors):
    if not isinstance(tensors, dict) or len(tensors) == 0:
        raise ValueError(f"層のテンソルは 1 つ以上の名前付きの dict にしてください: {name}")
    for key in tensors:
        if not isinstance(key, str) or key == "":
            raise ValueError(f"テンソルの名前は空でない文字列にしてください: {name}")


# {"責務":{"encode_layer":"1 層のテンソルの組を、書き出す 1 つのバイト列（payload）にする"},
#  "処理":["テンソルの組の形を検査する","use_torch が None なら torch が使えるかで決める","torch 形式なら torch.save で書く","標準ライブラリ形式なら、値が bytes であることを確かめ、目次と値を連結する"],
#  "引数":{"tensors":"テンソル名から値への dict。標準ライブラリ形式の時は値を bytes にする","use_torch":"True で torch 形式、False で標準ライブラリ形式、None で自動"},
#  "戻り値":{"payload":"書き出すバイト列（bytes）"},
#  "副作用":{"ファイル":"なし","外部接続":"なし"},
#  "エラー":{"ValueError":"テンソルの形が不正、標準ライブラリ形式で値が bytes でない、または torch を使う指定なのに import できない時"}}
def encode_layer(tensors, use_torch=None):
    _check_tensors("encode_layer", tensors)
    if use_torch is None:
        # 指定が無ければ、torch が使える時だけ torch 形式にする
        use_torch = _has_torch()
    if use_torch:
        if not _has_torch():
            raise ValueError("torch が import できないため use_torch=True は使えません")
        import torch
        buf = io.BytesIO()
        torch.save(tensors, buf)
        return buf.getvalue()

    # 標準ライブラリ形式: 値は bytes だけを受け付ける
    names = []
    lengths = []
    chunks = []
    for key, value in tensors.items():
        if not isinstance(value, (bytes, bytearray)):
            raise ValueError(f"標準ライブラリ形式では値を bytes にしてください: {key}")
        names.append(key)
        lengths.append(len(value))
        chunks.append(bytes(value))
    # 目次（名前と長さ）を JSON にして、先頭に置く
    header = json.dumps({"names": names, "lengths": lengths}, ensure_ascii=False).encode("utf-8")
    return _MAGIC + _HEADER_LEN.pack(len(header)) + header + b"".join(chunks)


# {"責務":{"decode_layer":"encode_layer が作った payload を、テンソルの組に戻す"},
#  "処理":["bytes であることを確かめる","先頭の印が標準ライブラリ形式なら、目次に従って値を切り出す","それ以外は torch.load で読む（weights_only）"],
#  "引数":{"payload":"encode_layer が作ったバイト列"},
#  "戻り値":{"tensors":"テンソル名から値への dict（標準ライブラリ形式は値が bytes）"},
#  "副作用":{"ファイル":"なし","外部接続":"なし"},
#  "エラー":{"ValueError":"bytes でない、標準ライブラリ形式の目次や長さが壊れている、または torch 形式なのに torch が無い時"}}
def decode_layer(payload):
    if not isinstance(payload, (bytes, bytearray)):
        raise ValueError("payload は bytes にしてください")
    payload = bytes(payload)
    if payload.startswith(_MAGIC):
        # 標準ライブラリ形式: 目次の長さを読み、続く JSON を解く
        pos = len(_MAGIC)
        if len(payload) < pos + _HEADER_LEN.size:
            raise ValueError("payload が短すぎます（目次の長さが足りません）")
        (header_len,) = _HEADER_LEN.unpack_from(payload, pos)
        pos += _HEADER_LEN.size
        if len(payload) < pos + header_len:
            raise ValueError("payload が短すぎます（目次が足りません）")
        try:
            header = json.loads(payload[pos:pos + header_len].decode("utf-8"))
        except ValueError as e:
            raise ValueError("payload の目次が壊れています") from e
        pos += header_len
        names = header.get("names")
        lengths = header.get("lengths")
        if not isinstance(names, list) or not isinstance(lengths, list) or len(names) != len(lengths):
            raise ValueError("payload の目次の形が不正です")
        tensors = {}
        for key, size in zip(names, lengths):
            # 値の長さが足りなければ壊れているとみなす
            if isinstance(size, bool) or not isinstance(size, int) or size < 0 or pos + size > len(payload):
                raise ValueError(f"payload の値が足りません: {key}")
            tensors[key] = payload[pos:pos + size]
            pos += size
        return tensors

    # torch 形式: torch が無ければ読めない
    if not _has_torch():
        raise ValueError("torch 形式の payload は torch が無いと読めません")
    import torch
    return torch.load(io.BytesIO(payload), weights_only=True)


# {"責務":{"write_manifest_file":"目次を検査してから、JSON として dest_dir/manifest.json に原子的に置き換える"},
#  "処理":["目次の形を verify_manifest で検査する","JSON にして UTF-8 のバイト列にする","shard_atomic_write で manifest.json を置き換える"],
#  "引数":{"dest_dir":"目次を置くフォルダ（存在すること）","manifest":"目次の dict"},
#  "戻り値":{"path":"書いた目次のパス"},
#  "副作用":{"ファイル":"dest_dir/manifest.json を作るか置き換える"},
#  "エラー":{"ValueError":"目次の形が不正、またはフォルダの指定が不正な時","OSError":"書き込みの失敗はそのまま送出する"}}
def write_manifest_file(dest_dir, manifest):
    if not isinstance(dest_dir, str) or dest_dir == "":
        raise ValueError("保存先のフォルダは空でない文字列にしてください")
    shard_manifest.verify_manifest(manifest)
    data = json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")
    path = os.path.join(dest_dir, MANIFEST_NAME)
    shard_atomic_write.atomic_write_shard(path, data)
    return path


# {"責務":{"_check_layers_for_write":"書き出す層の列（(名前, テンソルの組) の列）の形を検査する"},
#  "引数":{"layers":"(名前, テンソルの組) の列"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"列が空、組の形が違う、名前が不正、またはテンソルの組が不正な時"}}
def _check_layers_for_write(layers):
    if not isinstance(layers, (list, tuple)) or len(layers) == 0:
        raise ValueError("層の列は 1 つ以上の (名前, テンソルの組) の列で指定してください")
    for item in layers:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError("各層は (名前, テンソルの組) の組で指定してください")
        name, tensors = item
        if not isinstance(name, str) or name == "":
            raise ValueError("層の名前は空でない文字列にしてください")
        _check_tensors(name, tensors)


# {"責務":{"write_layer_shards":"層の名前とテンソルの組を推論の順に 1 層 1 シャードで書き、最後に complete の目次を置く"},
#  "処理":["引数の形を検査する","各層を payload にし、shard_plan で番号と分割を計画する","writing の目次を先に置く","計画の順に各シャードを atomic に書き、sha256 を記録する","sha256 をそろえた complete の目次を置き換える"],
#  "引数":{"dest_dir":"シャードを書くフォルダ（無ければ作る）","layers":"推論の順に並んだ (層の名前, テンソルの組) の列","architecture":"構造の名前と主要な寸法（dict）","source_digest":"正本のダイジェスト（空でない文字列）","max_bytes":"1 シャードの上限バイト数（None なら分割しない）","use_torch":"payload の形式（True・False・None は自動）"},
#  "戻り値":{"manifest":"書き終えた complete の目次の dict"},
#  "副作用":{"ファイル":"dest_dir に NNNNN.safetensors と manifest.json を書く（同名は置き換える）"},
#  "エラー":{"ValueError":"引数の形や値が不正な時（ファイルは書く前に拒否する）","OSError":"書き込みの失敗はそのまま送出する"}}
def write_layer_shards(dest_dir, layers, architecture, source_digest, max_bytes=None, use_torch=None):
    if not isinstance(dest_dir, str) or dest_dir == "":
        raise ValueError("保存先のフォルダは空でない文字列にしてください")
    _check_layers_for_write(layers)

    # 先に payload を作り、各層のバイト数で計画する（不正な層名や上限はここで拒否する）
    payloads = {}
    order = []
    for name, tensors in layers:
        payloads[name] = encode_layer(tensors, use_torch=use_torch)
        order.append((name, len(payloads[name])))
    plan = shard_plan.plan_shards(order, max_bytes=max_bytes)

    # 書く前に writing の目次を置く（途中で止まっても再開できるようにする）
    # 目次の検査はファイルに触れないので、保存先を作る前に済ませる
    writing = shard_manifest.build_manifest(plan, source_digest, architecture, {}, status="writing")
    os.makedirs(dest_dir, exist_ok=True)
    write_manifest_file(dest_dir, writing)

    # 層ごとに、計画の順に payload を切り出して 1 シャードずつ書く
    offsets = {name: 0 for name, _ in order}
    sha256s = {}
    for item in plan:
        start = offsets[item["layer"]]
        chunk = payloads[item["layer"]][start:start + item["bytes"]]
        offsets[item["layer"]] = start + item["bytes"]
        path = os.path.join(dest_dir, item["filename"])
        shard_atomic_write.atomic_write_shard(path, chunk)
        sha256s[item["filename"]] = hashlib.sha256(chunk).hexdigest()

    # 全シャードの sha256 がそろったら complete の目次に置き換える
    complete = shard_manifest.build_manifest(plan, source_digest, architecture, sha256s, status="complete")
    write_manifest_file(dest_dir, complete)
    return complete
