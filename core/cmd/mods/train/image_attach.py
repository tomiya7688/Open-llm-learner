# チャット画面に添付する画像の検査（U3717）。サイズと形式だけを確かめる純粋な関数で、ファイルの読込みや通信はしない。

# 添付を許す画像の形式（MIME 型）
_ALLOWED_MIME = ("image/png", "image/jpeg", "image/webp", "image/gif")


# {"責務":{"check_image":"添付する画像の名前・サイズ・形式が許される範囲かを確かめ、結果の dict を返す"},
#  "処理":["名前が空でない str か確かめる","サイズが bool でない int か確かめる","上限が正の int か確かめる",
#          "サイズが 0 でなく上限以下か確かめる","形式が許す一覧（png・jpeg・webp・gif）に含まれるか確かめる",
#          "{\"ok\": True, \"kind\": 形式} を返す"],
#  "引数":{"filename":"画像のファイル名（空でない str）","size_bytes":"画像のサイズ（バイト数、int）",
#          "mime":"MIME 型（image/png・image/jpeg・image/webp・image/gif のいずれか）",
#          "max_bytes":"許すサイズの上限（正の int、既定値は 5,000,000）"},
#  "戻り値":{"result":"{\"ok\": True, \"kind\": mime} の dict"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"名前・サイズ・上限の型や値が不正、サイズが 0 または上限超過、形式が許されていない"}}
def check_image(filename, size_bytes, mime, max_bytes=5_000_000):
    # ファイル名は空でない文字列でなければならない
    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("filename は空でない str である必要があります")
    # サイズと上限は bool を除く int でなければならない
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise ValueError("size_bytes は int である必要があります")
    if isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or max_bytes <= 0:
        raise ValueError("max_bytes は正の int である必要があります")
    # 空の画像は添付として意味がないので拒否する
    if size_bytes <= 0:
        raise ValueError("画像のサイズは 0 より大きい必要があります")
    # 上限を超える画像は拒否する
    if size_bytes > max_bytes:
        raise ValueError(f"画像のサイズは {max_bytes} バイト以下である必要があります")
    # 許す形式以外は拒否する
    if mime not in _ALLOWED_MIME:
        raise ValueError(f"未対応の形式です: {mime!r}")
    return {"ok": True, "kind": mime}
