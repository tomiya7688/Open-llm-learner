# 判断: 層番号は 0〜99999 の int に限り、5 桁ゼロ埋めする。拡張子は "bin" と "safetensors" だけを受け付け、大文字や前後の空白は正規化せずに ValueError とする。
# 層番号の上限。5 桁で表せる最大値に合わせている
MAX_LAYER_INDEX = 99999
# 受け付ける拡張子。モデル重みの保存形式として想定している 2 種類に限る
ALLOWED_EXTENSIONS = ("bin", "safetensors")


# {"責務": "層番号と拡張子からシャードファイル名を作る", "処理": "層番号を 5 桁ゼロ埋めし、layer-番号.拡張子 の形の名前を組み立てる。範囲外の番号や許可されていない拡張子は弾く", "引数": {"layer_index": "層番号。0〜99999 の int（bool 不可）", "ext": "拡張子。bin または safetensors の str"}, "戻り値": "layer-00003.safetensors の形の文字列", "エラー": {"TypeError": "layer_index が int でない、または bool。ext が str でない", "ValueError": "layer_index が 0〜99999 の範囲外。ext が許可された拡張子でない"}}
def shard_name_text(layer_index: int, ext: str) -> str:
    # 型を先に確認する。bool は int として扱うと True が 1 になり、誤った名前が出来てしまうため拒否する
    if isinstance(layer_index, bool) or not isinstance(layer_index, int):
        raise TypeError("layer_index は int で指定してください")
    if not isinstance(ext, str):
        raise TypeError("ext は str で指定してください")
    # 番号の範囲を確認する。6 桁以上になるとゼロ埋めの幅が崩れ、名前の並び順も揃わなくなる
    if layer_index < 0 or layer_index > MAX_LAYER_INDEX:
        raise ValueError("layer_index は 0〜99999 の範囲で指定してください")
    # 拡張子は完全一致だけを許可する。大文字化や空白の除去で黙って直すと、呼び出し側の誤りが見えなくなるため
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError("ext は bin または safetensors で指定してください")
    # 5 桁のゼロ埋めで、ファイル一覧を名前順に並べた時も層の順番どおりになる
    return f"layer-{layer_index:05d}.{ext}"
