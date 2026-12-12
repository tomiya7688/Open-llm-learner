# 疎な量子化の保存（U551）。0 でない要素の位置（インデックス）と、ブロック単位で量子化した値を分けて保存し、読み戻すと密な配列に戻せるようにする。
# {"責務":{"module":"テンソルの 0 でない要素を位置と int8 の量子化値に分けて保存し、読み戻して密なテンソルに戻す。ゼロの割合の計算と、しきい値未満をゼロにする処理も持つ"},
#  "処理":["入力（テンソル・しきい値・保存形式）を検査し、不正な入力は InputError で拒否する","しきい値未満の要素と 0 の要素を除き、残りの位置を記録する","残りの値を 32 要素ごとのブロックに分け、ブロックの最大絶対値から scale（f16）と int8 の量子化値を作る","読み戻しでは位置に量子化値を戻し、ブロックの scale を掛けて密な fp32 のテンソルを作る"],
#  "引数":[],"戻り値":[],
#  "副作用":{"ファイル":"save_sparse は指定のファイルを一時ファイル経由で書く（既存の atomic_io を使う）"},
#  "補足":["量子化は q8_0 と同じ考え方（ブロック 32、int8、ブロックごとの scale）。ただし scale は f16 に丸めた値を使う","密な量子化（quantize.py の q8_0・q4_0）とは別の単位で、疎な配列の要素だけを対象にする"]}
import math

import torch

import atomic_io

FORMAT = "sparse-q8-v1"  # 保存形式の名前（enc の format）
BLOCK = 32  # 量子化ブロックの要素数（q8_0 と同じ 32）
QMAX = 127  # int8 の対称量子化の最大値
SAVE_FILE = "sparse_quant.pt"  # save_sparse の既定のファイル名


# {"責務":{"InputError":"疎な量子化の入力（形・しきい値・値・保存形式）が不正なことを表す例外"},
#  "補足":["ValueError を継承し、既存の呼び出し側が ValueError として受けられるようにする"]}
class InputError(ValueError):
    pass


# {"責務":{"_check_tensor":"量子化の入力テンソルが、空でなく有限な浮動小数点であることを確かめる"},
#  "引数":{"tensor":"検査するテンソル"},"戻り値":[],
#  "エラー":{"InputError":"テンソルでない・浮動小数点でない・空・NaN か無限大を含む時"}}
def _check_tensor(tensor):
    if not isinstance(tensor, torch.Tensor):
        raise InputError("入力は torch.Tensor にしてください")
    if not torch.is_floating_point(tensor):
        raise InputError("入力は浮動小数点のテンソルにしてください")
    if tensor.numel() == 0:
        raise InputError("空のテンソルは扱えません")
    # NaN と無限大は量子化の scale を壊すため、入口で拒否する
    if not bool(torch.isfinite(tensor).all()):
        raise InputError("NaN または無限大を含むテンソルは扱えません")


# {"責務":{"_check_threshold":"しきい値が、0 以上の有限な実数であることを確かめる"},
#  "引数":{"threshold":"検査するしきい値"},"戻り値":[],
#  "エラー":{"InputError":"数でない・真偽値・負・NaN・無限大の時"}}
def _check_threshold(threshold):
    # 真偽値は int の一種なので、しきい値として受けない
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise InputError("しきい値は数で指定してください")
    if not math.isfinite(threshold):
        raise InputError("しきい値は有限な数にしてください")
    if threshold < 0:
        raise InputError("しきい値は 0 以上にしてください")


# {"責務":{"zero_ratio":"テンソルの要素のうち、0 の割合（0 以上 1 以下）を返す"},
#  "処理":["入力を検査する","0 と等しい要素の数を数え、全体の要素数で割る"],
#  "引数":{"tensor":"浮動小数点のテンソル（空・NaN・無限大は拒否）"},
#  "戻り値":{"ratio":"0 の要素の割合（float）"},
#  "エラー":{"InputError":"入力が不正な時"}}
def zero_ratio(tensor):
    _check_tensor(tensor)
    flat = tensor.detach().reshape(-1)
    zeros = int((flat == 0).sum().item())
    return zeros / flat.numel()


# {"責務":{"apply_threshold":"絶対値がしきい値未満の要素を 0 にした、同じ形のテンソルを返す"},
#  "処理":["入力としきい値を検査する","絶対値が threshold 未満の要素を 0 にする","元のテンソルは変えず、新しいテンソルを返す"],
#  "引数":{"tensor":"浮動小数点のテンソル","threshold":"0 以上の有限な数。これ未満の絶対値をゼロにする"},
#  "戻り値":{"out":"形と型が元と同じで、小さい要素が 0 になったテンソル"},
#  "エラー":{"InputError":"入力・しきい値が不正な時"},
#  "補足":["threshold が 0 の時は、元の 0 以外の値をそのまま残す"]}
def apply_threshold(tensor, threshold):
    _check_tensor(tensor)
    _check_threshold(threshold)
    out = tensor.detach().clone()
    out[out.abs() < threshold] = 0
    return out


# {"責務":{"encode":"テンソルを、0 でない要素の位置と、ブロック単位の int8 の量子化値に分けて保存用の辞書にする"},
#  "処理":["入力としきい値を検査する","絶対値がしきい値以上で、0 でない要素の位置を求める","残った値を 32 要素ごとのブロックに分け、ブロックの最大絶対値を 127 で割って f16 の scale にする","scale で割って丸め、-127 から 127 の int8 にする","位置・量子化値・scale・形を辞書に入れる"],
#  "引数":{"tensor":"浮動小数点のテンソル（空・NaN・無限大は拒否）","threshold":"0 以上の有限な数。既定は 0（0 だけを省く）"},
#  "戻り値":{"enc":"保存用の辞書（format・shape・numel・indices・q・scales）"},
#  "エラー":{"InputError":"入力・しきい値が不正な時"},
#  "補足":["0 の要素はすべて位置に含めない。全部が 0 なら indices と q と scales は空になる","位置は要素数が 2^31 未満なら int32、それ以上なら int64 にする"]}
def encode(tensor, threshold=0.0):
    _check_tensor(tensor)
    _check_threshold(threshold)
    flat = tensor.detach().to(torch.float32).reshape(-1).cpu()
    # 0 でない、かつしきい値以上の要素だけを残す
    keep = (flat != 0) & (flat.abs() >= threshold)
    positions = torch.nonzero(keep, as_tuple=False).reshape(-1)
    values = flat[positions]
    index_dtype = torch.int32 if flat.numel() < 2 ** 31 else torch.int64
    indices = positions.to(index_dtype)

    nnz = values.numel()
    if nnz == 0:
        q = torch.zeros(0, dtype=torch.int8)
        scales = torch.zeros(0, dtype=torch.float16)
    else:
        # ブロックの末尾を 0 で埋めて 32 の倍数にする（埋めた 0 は最大絶対値に影響しない）
        pad = (-nnz) % BLOCK
        padded = torch.cat([values, torch.zeros(pad, dtype=torch.float32)]).reshape(-1, BLOCK)
        absmax = padded.abs().amax(dim=1)
        # scale は f16 に丸めてから使い、保存する値と割る値を一致させる
        scales = (absmax / QMAX).to(torch.float16)
        scale_f32 = scales.to(torch.float32)
        # f16 に丸めた結果が 0 になるブロックは、割り算を避けるため 1 とする（その要素は 0 に丸まる）
        safe = torch.where(scale_f32 == 0, torch.ones_like(scale_f32), scale_f32)
        quant = torch.round(padded / safe.reshape(-1, 1)).clamp(-QMAX, QMAX)
        q = quant.reshape(-1)[:nnz].to(torch.int8)
    return {"format": FORMAT, "shape": list(tensor.shape), "numel": int(flat.numel()),
            "block": BLOCK, "indices": indices.clone(), "q": q.clone(), "scales": scales.clone()}


# {"責務":{"_check_encoded":"保存用の辞書の形式・長さ・位置の範囲が正しいことを確かめる"},
#  "引数":{"enc":"encode の結果の辞書"},"戻り値":[],
#  "エラー":{"InputError":"辞書の形式・型・長さ・位置の範囲・順序が正しくない時"}}
def _check_encoded(enc):
    if not isinstance(enc, dict):
        raise InputError("保存形式は辞書にしてください")
    if enc.get("format") != FORMAT:
        raise InputError("保存形式の名前が違います")
    for key in ("shape", "numel", "block", "indices", "q", "scales"):
        if key not in enc:
            raise InputError(f"保存形式に {key} がありません")
    shape = enc["shape"]
    if not isinstance(shape, (list, tuple)) or not all(isinstance(s, int) and s > 0 for s in shape):
        raise InputError("形は正の整数の並びにしてください")
    numel = enc["numel"]
    if isinstance(numel, bool) or not isinstance(numel, int) or numel <= 0:
        raise InputError("要素数は正の整数にしてください")
    if math.prod(shape) != numel:
        raise InputError("形と要素数が合いません")
    if enc["block"] != BLOCK:
        raise InputError("ブロックの要素数が対応していません")
    indices, q, scales = enc["indices"], enc["q"], enc["scales"]
    if not (isinstance(indices, torch.Tensor) and isinstance(q, torch.Tensor) and isinstance(scales, torch.Tensor)):
        raise InputError("indices・q・scales はテンソルにしてください")
    if indices.dim() != 1 or q.dim() != 1 or scales.dim() != 1:
        raise InputError("indices・q・scales は 1 次元にしてください")
    if indices.dtype not in (torch.int32, torch.int64):
        raise InputError("indices は整数のテンソルにしてください")
    if q.dtype != torch.int8 or scales.dtype != torch.float16:
        raise InputError("q は int8、scales は f16 にしてください")
    nnz = indices.numel()
    if q.numel() != nnz:
        raise InputError("indices と q の長さが合いません")
    if scales.numel() != math.ceil(nnz / BLOCK):
        raise InputError("scales の長さが要素数のブロック数と合いません")
    if nnz:
        # 位置は範囲内で、狭義の昇順（重複なし）であること
        if int(indices.min()) < 0 or int(indices.max()) >= numel:
            raise InputError("位置が要素数の範囲を外れています")
        if nnz > 1 and not bool((indices[1:] > indices[:-1]).all()):
            raise InputError("位置は重複なく昇順にしてください")


# {"責務":{"decode":"encode の結果から、0 を含む密な fp32 のテンソルを組み直す"},
#  "処理":["保存形式を検査する","shape が指定されていれば、保存された形と一致するか確かめる","scale を各要素に当て、量子化値に掛けて値にする","位置に値を入れ、残りは 0 のテンソルを作り、保存された形に戻す"],
#  "引数":{"enc":"encode の結果の辞書","shape":"任意。期待する形。指定時は保存された形と一致しなければ拒否する"},
#  "戻り値":{"tensor":"fp32 の密なテンソル（保存された形）"},
#  "エラー":{"InputError":"保存形式が不正、または shape が保存された形と合わない時"},
#  "補足":["0 の要素は、保存していないため 0 として復元される"]}
def decode(enc, shape=None):
    _check_encoded(enc)
    if shape is not None and list(shape) != list(enc["shape"]):
        raise InputError("指定の形と保存された形が合いません")
    numel = enc["numel"]
    indices = enc["indices"].to(torch.int64)
    nnz = indices.numel()
    out = torch.zeros(numel, dtype=torch.float32)
    if nnz:
        # 各要素の scale は、そのブロックの scale（要素の番号 // 32）を使う
        block_of = torch.arange(nnz) // BLOCK
        values = enc["q"].to(torch.float32) * enc["scales"].to(torch.float32)[block_of]
        out[indices] = values
    return out.reshape(list(enc["shape"]))


# {"責務":{"byte_size":"保存用の辞書が占める大きさ（バイト）を返す。位置・量子化値・scale の合計"},
#  "引数":{"enc":"encode の結果の辞書"},"戻り値":{"bytes":"位置・量子化値・scale の合計のバイト数（int）"},
#  "エラー":{"InputError":"保存形式が不正な時"}}
def byte_size(enc):
    _check_encoded(enc)
    return int(enc["indices"].numel() * enc["indices"].element_size()
               + enc["q"].numel() * enc["q"].element_size()
               + enc["scales"].numel() * enc["scales"].element_size())


# {"責務":{"save_sparse":"保存用の辞書を、一時ファイル経由で指定のファイルに書く"},
#  "処理":["保存形式を検査する","atomic_io で書く（途中で壊れたファイルを残さない）"],
#  "引数":{"enc":"encode の結果の辞書","path":"書き出すファイルのパス"},
#  "戻り値":{"path":"書いたファイルのパス"},
#  "副作用":{"ファイル":"path に辞書を書く"},
#  "エラー":{"InputError":"保存形式が不正な時"}}
def save_sparse(enc, path):
    _check_encoded(enc)
    atomic_io.atomic_torch_save(enc, path)
    return path


# {"責務":{"load_sparse":"save_sparse で書いたファイルを読み、検査してから保存用の辞書として返す"},
#  "処理":["ファイルを重みのみの読み込みで開く","保存形式を検査する"],
#  "引数":{"path":"読み込むファイルのパス"},
#  "戻り値":{"enc":"保存用の辞書"},
#  "エラー":{"InputError":"保存形式が不正な時"}}
def load_sparse(path):
    enc = torch.load(path, map_location="cpu", weights_only=True)
    _check_encoded(enc)
    return enc
