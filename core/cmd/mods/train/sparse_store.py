# 疎な重みの保存（U280）。0 以外の値と、0 かどうかの印（ビットマップ）だけを残し、枝刈りの後のファイルを小さくする。
# {"責務":{"module":"重みの辞書を、ビットマップ（1 要素 1 ビット）と 0 以外の値に分けて保存し、読み戻す"},
#  "処理":["要素ごとに 0 以外かを 8 要素ずつビットにまとめる","0 以外の値だけを fp32 の列にする","読み戻しでビットマップから元の形の重みを組み直す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"save は指定のファイルを書く（sparse.pt）"}}
import torch

SPARSE_FILE = "sparse.pt"
FORMAT_TAG = "sparse-v1"
_WEIGHTS_BIT = torch.tensor([1, 2, 4, 8, 16, 32, 64, 128], dtype=torch.uint8)


def _pack_bits(mask):
    # {"責務":{"_pack_bits":"真偽の列を 8 個ずつ 1 バイトにまとめる"},"引数":{"mask":"真偽値の 1 次元テンソル"},"戻り値":{"packed":"uint8 のテンソル（末尾は 0 で埋める）"}}
    pad = (-mask.numel()) % 8
    bits = torch.cat([mask.to(torch.uint8), torch.zeros(pad, dtype=torch.uint8)]).reshape(-1, 8)
    return (bits * _WEIGHTS_BIT).sum(dim=1).to(torch.uint8)


def _unpack_bits(packed, count):
    # {"責務":{"_unpack_bits":"8 個ずつのバイトを真偽の列に戻す"},"引数":{"packed":"uint8 のテンソル","count":"元の要素数"},"戻り値":{"mask":"count 個の真偽値のテンソル"}}
    bits = (packed.reshape(-1, 1) & _WEIGHTS_BIT.reshape(1, 8)) != 0
    return bits.reshape(-1)[:count]


def pack(state):
    # {"責務":{"pack":"重みの辞書を保存用の辞書にする（2 次元以上の浮動小数点は疎な形、それ以外は密なまま）"},"処理":["2 次元以上の浮動小数点の重みは、印と値に分ける","それ以外は そのまま入れる"],"引数":{"state":"重みの辞書"},"戻り値":{"packed":"保存用の辞書（format を含む）"}}
    items = {}
    for name, t in state.items():
        if torch.is_floating_point(t) and t.dim() >= 2:
            flat = t.reshape(-1).detach().cpu()
            mask = flat != 0
            items[name] = {"sparse": True, "shape": list(t.shape), "bits": _pack_bits(mask),
                           "values": flat[mask].to(torch.float32).clone()}
        else:
            items[name] = {"sparse": False, "tensor": t.detach().cpu()}
    return {"format": FORMAT_TAG, "items": items}


def unpack(packed):
    # {"責務":{"unpack":"pack の結果から元の重みの辞書を組み直す"},"処理":["印から 0 以外の位置を求める","値を位置に入れ、元の形に戻す"],"引数":{"packed":"pack の結果"},"戻り値":{"state":"重みの辞書"},"エラー":{"ValueError":"形式が違う、または値の数が印と合わない時"}}
    if not isinstance(packed, dict) or packed.get("format") != FORMAT_TAG or not isinstance(packed.get("items"), dict):
        raise ValueError("疎な重みの形式が違います")
    state = {}
    for name, item in packed["items"].items():
        if not item["sparse"]:
            state[name] = item["tensor"]
            continue
        shape = tuple(item["shape"])
        count = 1
        for d in shape:
            count *= d
        mask = _unpack_bits(item["bits"], count)
        if int(mask.sum()) != item["values"].numel():
            raise ValueError(f"{name}: 値の数が印と合いません")
        dense = torch.zeros(count, dtype=torch.float32)
        dense[mask] = item["values"]
        state[name] = dense.reshape(shape)
    return state


def save(state, path):
    # {"責務":{"save":"重みの辞書を疎な形で指定のファイルに保存する"},"処理":["pack してから torch.save する"],"引数":{"state":"重みの辞書","path":"保存先"},"戻り値":{"nbytes":"保存したファイルの大きさ（バイト）"},"副作用":{"ファイル":"path を書く"}}
    import os
    torch.save(pack(state), path)
    return os.path.getsize(path)


def load(path):
    # {"責務":{"load":"疎な形で保存した重みを読み、元の辞書に戻す"},"引数":{"path":"保存先"},"戻り値":{"state":"重みの辞書"},"エラー":{"ValueError":"形式が違う時"}}
    return unpack(torch.load(path, map_location="cpu", weights_only=True))
