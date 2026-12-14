# JPEG の Exif（APP1）から GPS の情報を取り除く。位置の値を含む GPS の IFD と、その値の領域を 0 で上書きする（U1906）。
# {"責務":{"exif_strip":"JPEG のバイト列を読み、Exif の GPS の IFD ポインタと、その先の値を 0 にした JPEG を返す"},
#  "処理":["SOI を確かめ、マーカーを順にたどる","APP1 の Exif なら TIFF の IFD0 を読み、GPS の IFD ポインタを探す","GPS の IFD の項目と、その値の領域を 0 で上書きし、ポインタも 0 にする","SOS の後は EOI まで届くことを確かめる","長さは変えないので、出力は入力と同じ長さになる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（引数のバイト列を書き換えた新しいバイト列を返す）"}}
import struct

# JPEG のマーカーの値（先頭の 0xFF の次の 1 バイト）
MARKER_TEM = 0x01
MARKER_SOI = 0xD8
MARKER_EOI = 0xD9
MARKER_SOS = 0xDA
MARKER_APP1 = 0xE1
MARKER_RST_FIRST = 0xD0
MARKER_RST_LAST = 0xD7

# Exif の先頭（APP1 の中身の先頭に付く識別子）
EXIF_HEADER = b"Exif\x00\x00"

# Exif の IFD0 にある GPS の IFD へのポインタのタグ番号
TAG_GPS_IFD_POINTER = 0x8825

# TIFF の型ごとの 1 要素の大きさ（バイト）。未知の型は ValueError にする
TIFF_TYPE_SIZES = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8, 11: 4, 12: 8}


# {"責務":{"strip_gps":"JPEG のバイト列から Exif の GPS の情報を取り除いた新しい JPEG のバイト列を返す"},
#  "引数":{"jpeg_bytes":"JPEG のバイト列（bytes か bytearray）"},
#  "戻り値":"GPS の IFD と値を 0 で上書きした、入力と同じ長さの bytes",
#  "エラー":"JPEG でない・途中で切れている・Exif の構造が壊れている時は ValueError",
#  "副作用":{"ファイル":"なし"}}
def strip_gps(jpeg_bytes):
    # 入力の型を確かめ、書き換え用の bytearray にコピーする
    if not isinstance(jpeg_bytes, (bytes, bytearray)):
        raise ValueError("JPEG のバイト列を渡してください")
    data = bytearray(jpeg_bytes)
    if len(data) < 2 or data[0] != 0xFF or data[1] != MARKER_SOI:
        raise ValueError("JPEG ではありません（SOI がありません）")

    pos = 2
    while True:
        # マーカーの先頭（0xFF）と、続く種類を読む
        if pos + 2 > len(data):
            raise ValueError("JPEG が途中で切れています")
        if data[pos] != 0xFF:
            raise ValueError("JPEG のマーカーが壊れています")
        marker = data[pos + 1]
        if marker == 0xFF:
            # 埋め草の 0xFF は 1 バイトずつ読み飛ばす
            pos += 1
            continue
        if marker == MARKER_EOI:
            raise ValueError("画像データ（SOS）がありません")
        if marker == MARKER_TEM or MARKER_RST_FIRST <= marker <= MARKER_RST_LAST:
            # 長さを持たないマーカーは 2 バイトだけ進める
            pos += 2
            continue

        # 長さを持つセグメント（長さ自身の 2 バイトを含む）を読む
        if pos + 4 > len(data):
            raise ValueError("JPEG が途中で切れています")
        seg_len = struct.unpack_from(">H", data, pos + 2)[0]
        seg_end = pos + 2 + seg_len
        if seg_len < 2 or seg_end > len(data):
            raise ValueError("JPEG のセグメントの長さが不正、または途中で切れています")

        if marker == MARKER_SOS:
            # SOS の後の画像データは EOI まで続く。EOI が無ければ途中で切れている
            eoi = data.find(b"\xff\xd9", seg_end)
            if eoi < 0:
                raise ValueError("JPEG が途中で切れています（EOI がありません）")
            return bytes(data)

        if marker == MARKER_APP1 and data[pos + 4:pos + 4 + len(EXIF_HEADER)] == EXIF_HEADER:
            # Exif の TIFF 部分（識別子の直後から、セグメントの終わりまで）の GPS を消す
            _strip_exif_gps(data, pos + 4 + len(EXIF_HEADER), seg_end)

        pos = seg_end


# {"責務":{"_strip_exif_gps":"Exif の TIFF 部分の IFD0 から GPS の IFD ポインタを探し、GPS の情報を 0 で上書きする"},
#  "引数":{"data":"JPEG の bytearray（その場で書き換える）","base":"TIFF 部分の先頭の位置","limit":"TIFF 部分の終わりの位置（この手前まで）"},
#  "戻り値":"なし",
#  "エラー":"TIFF の構造が壊れている時は ValueError",
#  "副作用":{"ファイル":"なし。data の GPS に関わる範囲を 0 にする"}}
def _strip_exif_gps(data, base, limit):
    # バイト順（II はリトルエンディアン、MM はビッグエンディアン）と 42 の確認
    order_mark = bytes(data[base:base + 2])
    if order_mark == b"II":
        order = "<"
    elif order_mark == b"MM":
        order = ">"
    else:
        raise ValueError("Exif のバイト順が不正です")
    if _read(data, base + 2, order + "H", limit) != 42:
        raise ValueError("Exif の TIFF のマジックが不正です")

    # IFD0 の項目を順に見て、GPS の IFD ポインタ（タグ 0x8825）を探す
    ifd0 = base + _read(data, base + 4, order + "I", limit)
    for entry in _iter_ifd_entries(data, ifd0, base, limit, order):
        tag = entry[0]
        if tag == TAG_GPS_IFD_POINTER:
            gps_ifd = base + entry[3]
            # GPS の IFD の内容を 0 にしてから、ポインタ自身も 0 にする
            _zero_gps_ifd(data, gps_ifd, base, limit, order)
            struct.pack_into(order + "I", data, entry[4], 0)
            return


# {"責務":{"_zero_gps_ifd":"GPS の IFD の項目と、項目が指す値の領域を 0 で上書きする"},
#  "引数":{"data":"JPEG の bytearray","gps_ifd":"GPS の IFD の位置（絶対位置）","base":"TIFF 部分の先頭","limit":"TIFF 部分の終わり","order":"バイト順の書式（< か >）"},
#  "戻り値":"なし",
#  "エラー":"範囲外の位置や未知の型は ValueError",
#  "副作用":{"ファイル":"なし。data の GPS の領域を 0 にする"}}
def _zero_gps_ifd(data, gps_ifd, base, limit, order):
    if gps_ifd < base or gps_ifd + 2 > limit:
        raise ValueError("GPS の IFD の位置が範囲外です")
    count = _read(data, gps_ifd, order + "H", limit)
    table_end = gps_ifd + 2 + 12 * count
    if table_end > limit:
        raise ValueError("GPS の IFD が範囲外です")

    # 項目が指す値（4 バイトを超えるもの）の領域を先に 0 にする
    for _tag, tiff_type, value_count, value_field, _field_pos in _iter_ifd_entries(data, gps_ifd, base, limit, order):
        size = _tiff_size(tiff_type) * value_count
        if size > 4:
            start = base + value_field
            if start < base or start + size > limit:
                raise ValueError("GPS の値の位置が範囲外です")
            data[start:start + size] = b"\x00" * size

    # 項目の表そのもの（タグ・型・個数・値）も 0 にする
    data[gps_ifd:table_end] = b"\x00" * (table_end - gps_ifd)


# {"責務":{"_iter_ifd_entries":"IFD の項目を 1 件ずつ、（タグ、型、個数、値、項目の絶対位置）の組で返す"},
#  "引数":{"data":"JPEG の bytearray","ifd":"IFD の絶対位置","base":"TIFF 部分の先頭","limit":"TIFF 部分の終わり","order":"バイト順の書式（< か >）"},
#  "戻り値":"（タグ、型、個数、値、値フィールドの絶対位置）の組のリスト。値フィールドの位置は値を書き換える時に使う",
#  "エラー":"IFD が範囲外なら ValueError",
#  "副作用":{"ファイル":"なし"}}
def _iter_ifd_entries(data, ifd, base, limit, order):
    if ifd < base or ifd + 2 > limit:
        raise ValueError("IFD の位置が範囲外です")
    count = _read(data, ifd, order + "H", limit)
    if ifd + 2 + 12 * count > limit:
        raise ValueError("IFD の項目が範囲外です")
    entries = []
    for i in range(count):
        entry_pos = ifd + 2 + 12 * i
        tag = _read(data, entry_pos, order + "H", limit)
        tiff_type = _read(data, entry_pos + 2, order + "H", limit)
        value_count = _read(data, entry_pos + 4, order + "I", limit)
        value = _read(data, entry_pos + 8, order + "I", limit)
        # 値フィールドは項目の 8 バイト目から 4 バイト。書き換えに使うため絶対位置も持つ
        entries.append((tag, tiff_type, value_count, value, entry_pos + 8))
    return entries


# {"責務":{"_read":"指定位置から書式の値を 1 つ読む。範囲外なら ValueError にする"},
#  "引数":{"data":"JPEG の bytearray","pos":"読む位置","fmt":"struct の書式","limit":"読んではいけない位置"},
#  "戻り値":"読んだ値",
#  "エラー":"範囲外なら ValueError",
#  "副作用":{"ファイル":"なし"}}
def _read(data, pos, fmt, limit):
    size = struct.calcsize(fmt)
    if pos < 0 or pos + size > limit:
        raise ValueError("Exif の値が範囲外です")
    return struct.unpack_from(fmt, data, pos)[0]


# {"責務":{"_tiff_size":"TIFF の型の 1 要素の大きさを返す"},
#  "引数":{"tiff_type":"TIFF の型の番号"},
#  "戻り値":"1 要素の大きさ（バイト）",
#  "エラー":"未知の型は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _tiff_size(tiff_type):
    if tiff_type not in TIFF_TYPE_SIZES:
        raise ValueError("Exif の未知の型です")
    return TIFF_TYPE_SIZES[tiff_type]
