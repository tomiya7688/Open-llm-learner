# 大きなデータの streaming read・chunking・shuffle buffer・sample index（U522）。
# {"責務":{"module":"大きい入力を一度にメモリへ読まず、行・塊の単位で流す。read_dataset_bytes は変えず、別の経路として使う"},
#  "処理":["行を一つずつ読む","固定行数の塊にする","shuffle buffer で局所的に混ぜる","行頭のバイト位置の索引で任意の行を読む"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"読むだけ"}}
import random


# {"責務":{"iter_lines":"ファイルを一行ずつ流す（全体を読まない）"},
#  "引数":{"path":"ファイル","encoding":"文字コード"},"戻り値":"改行を除いた行の generator（空行は除く）","エラー":"読めない時は ValueError"}
def iter_lines(path, encoding="utf-8"):
    try:
        with open(path, encoding=encoding) as f:
            for ln in f:
                ln = ln.rstrip("\r\n")
                if ln.strip():
                    yield ln
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc


# {"責務":{"chunked":"列を固定件数の塊にする"},
#  "引数":{"it":"反復可能","size":"塊の件数（1 以上）"},"戻り値":"リストの generator（最後の塊は短くてよい）","エラー":"size が 1 未満は ValueError"}
def chunked(it, size):
    if size < 1:
        raise ValueError("塊の件数は 1 以上にしてください")
    buf = []
    for x in it:
        buf.append(x)
        if len(buf) >= size:
            yield buf
            buf = []
    if buf:
        yield buf


# {"責務":{"shuffle_buffer":"buffer_size 件だけ保持して混ぜながら流す（全件を保持しない）"},
#  "処理":["バッファが満ちるまで貯める","満ちたら乱数で一件を取り出し、新しい一件で置き換える","最後に残りを混ぜて出す"],
#  "引数":{"it":"反復可能","buffer_size":"保持する件数","seed":"乱数の種"},"戻り値":"generator。件数と中身は入力と同じ"}
def shuffle_buffer(it, buffer_size, seed=0):
    if buffer_size < 1:
        raise ValueError("バッファの件数は 1 以上にしてください")
    rng = random.Random(seed)
    buf = []
    for x in it:
        if len(buf) < buffer_size:
            buf.append(x)
            continue
        j = rng.randrange(buffer_size)
        yield buf[j]
        buf[j] = x
    rng.shuffle(buf)
    yield from buf


# {"責務":{"build_index":"各行の先頭のバイト位置の索引を作る"},
#  "引数":{"path":"ファイル"},"戻り値":"オフセットのリスト（空行は除く）","エラー":"読めない時は ValueError"}
def build_index(path):
    offsets = []
    try:
        with open(path, "rb") as f:
            pos = 0
            for ln in f:
                if ln.strip():
                    offsets.append(pos)
                pos += len(ln)
    except OSError as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    return offsets


# {"責務":{"read_at":"索引を使い、指定の行だけを読む"},
#  "引数":{"path":"ファイル","offsets":"build_index の結果","i":"行番号","encoding":"文字コード"},"戻り値":"その行（改行なし）","エラー":"範囲外は IndexError"}
def read_at(path, offsets, i, encoding="utf-8"):
    off = offsets[i]
    with open(path, "rb") as f:
        f.seek(off)
        return f.readline().decode(encoding).rstrip("\r\n")


# {"責務":{"stream_chunks":"ファイルを、塊に分けて shuffle しながら流す"},
#  "引数":{"path":"ファイル","chunk_size":"塊の件数","buffer_size":"shuffle buffer の件数（0 なら混ぜない）","seed":"乱数の種"},
#  "戻り値":"行のリストの generator"}
def stream_chunks(path, chunk_size=1024, buffer_size=0, seed=0):
    it = iter_lines(path)
    if buffer_size > 0:
        it = shuffle_buffer(it, buffer_size, seed)
    return chunked(it, chunk_size)
