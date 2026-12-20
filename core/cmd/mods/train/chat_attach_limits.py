#!/usr/bin/env python3
# チャットの添付画像の大きさと種類を、送信前に検査する純粋な関数（Z142）。外部接続・ファイル入出力は行わない。
# {"責務":{"check_attachment":"添付画像の大きさ（バイト）と種類（png・jpeg・webp・gif）が許される範囲かを確かめる"},
#  "処理":["大きさが整数で 1 以上 上限以下か確かめる","種類が許可一覧に含まれるか確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}

# 添付画像の大きさの上限（バイト）。画面（gui/chat/image_attach.js）と同じ 5,000,000 バイト
MAX_ATTACH_BYTES = 5_000_000

# 送信を許す MIME 型の一覧（png・jpeg・webp・gif のみ）
ALLOWED_MIME = ("image/png", "image/jpeg", "image/webp", "image/gif")


# {"責務":{"check_attachment":"添付画像の大きさと種類を検査し、不正なら ValueError を出す"},"処理":["大きさが bool でない整数か確かめ、1 未満と上限超えを拒否する","種類が許可一覧にない時は拒否する","いずれも通れば何も返さない"],"引数":{"size_bytes":"画像の大きさ（バイト数の整数）","mime":"MIME 型の文字列（image/png など）"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"大きさが整数でない・1 未満・上限超過の時、または種類が許可外の時"},"補足":["上限ちょうどは許す","bool は int の一種だが大きさとして扱わないため拒否する"]}
def check_attachment(size_bytes, mime):
    # bool は int の部分型なので、真偽値を大きさとして受け付けないよう先に除く
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise ValueError("添付画像の大きさは整数で指定してください")
    # 0 以下は空の画像なので添付として意味がないため拒否する
    if size_bytes < 1:
        raise ValueError("添付画像の大きさは 1 バイト以上で指定してください")
    # 上限ちょうどは許し、超えたものだけを拒否する
    if size_bytes > MAX_ATTACH_BYTES:
        raise ValueError(f"添付画像の大きさは {MAX_ATTACH_BYTES} バイト以下にしてください")
    # 許可一覧にない種類は送らない
    if mime not in ALLOWED_MIME:
        raise ValueError(f"未対応の形式です: {mime}（png・jpeg・webp・gif のみ）")
