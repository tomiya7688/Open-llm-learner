# 学習データ（トークン列）の退避と、必要な区間だけの読み戻し（U841）。既存の spill.SpillArea を使い、既定は無効。
# {"責務":{"module":"学習データを固定長の区間に分けて退避先へ書き、学習の窓を必要な区間だけ読み戻す。既定は無効で、spill_data: true の時だけ trainer が使う"},
#  "処理":["put_tokens: 語彙の列を区間ごとに分け、退避先へ書く（上限と予約の見込みを先に確かめる）","DataStore.window: 指定の範囲に重なる区間だけを読んで語彙を返す","batch_from_store: spill.batch と同じ乱数の使い方で、退避先から学習の窓を作る","make_data_store: spill_data の印と退避先から作る。印があるのに退避先が無ければ拒否する"],
#  "副作用":{"ファイル":"SpillArea の専用サブフォルダへ data-N を書く（読み戻しはファイルを書かない）"},
#  "補足":["窓の値は spill.batch と同じ（同じ乱数で同じ位置を取るため、結果が一致する）","退避後は語彙の列をメモリに保持しない。len() は元の語彙の数を返す"]}
import io
import os

import torch

import spill

CHUNK_PREFIX = "data-"  # 学習データの区間の退避ファイル名の先頭
DEFAULT_CHUNK = 1 << 16  # 区間の長さ（語彙の数）。試験では小さくして複数の区間を確かめる


# {"責務":{"DataOffloadError":"学習データの退避の誤り（退避先が無い・上限や予約を超える・書き込みや読み戻しの失敗）を表す例外"}}
class DataOffloadError(spill.SpillError):
    pass


# {"責務":{"_pack":"語彙のテンソルを CPU 上の bytes にする"},"引数":{"t":"torch.Tensor（1 次元）"},"戻り値":{"data":"bytes"}}
def _pack(t):
    buf = io.BytesIO()
    torch.save(t.detach().cpu(), buf)
    return buf.getvalue()


# {"責務":{"_unpack":"bytes を語彙のテンソルに戻す"},"引数":{"data":"bytes"},"戻り値":{"tensor":"torch.Tensor（CPU 上）"}}
def _unpack(data):
    return torch.load(io.BytesIO(data), map_location="cpu", weights_only=True)


# {"責務":{"_drop":"書いた区間の退避ファイルを 1 つ消す（書き込みの途中で失敗した時の後始末）"},
#  "引数":{"area":"spill.SpillArea","name":"退避ファイル名"},"副作用":{"ファイル":"name のファイルを消し、記録からも外す"}}
def _drop(area, name):
    try:
        os.remove(os.path.join(area.root, name))
    except FileNotFoundError:
        pass
    area.sizes.pop(name, None)


# {"責務":{"put_tokens":"語彙の列を区間ごとに退避先へ書き、読み戻し用の DataStore を返す"},
#  "処理":["予約（最適化の状態・重み・勾配の見込み）と語彙の大きさの合計が上限を超えるなら書かずに拒否する","区間ごとに put する。途中で失敗したら書いた区間を消す"],
#  "引数":{"area":"spill.SpillArea","tokens":"語彙の列（1 次元）","chunk":"区間の長さ（省略時は DEFAULT_CHUNK）","reserved_bytes":"先に予約済みのバイト数（最適化の状態などの分）"},
#  "戻り値":{"store":"DataStore"},"副作用":{"ファイル":"区間ごとに data-N を書く"},
#  "エラー":{"DataOffloadError":"退避先が SpillArea でない・区間の長さが負・上限や予約を超える・書き込みの失敗"}}
def put_tokens(area, tokens, chunk=None, reserved_bytes=0):
    if not isinstance(area, spill.SpillArea):
        raise DataOffloadError("退避先が使えないため、学習データを退避できません（spill_dir と spill_limit_bytes を確かめてください）")
    chunk = chunk or DEFAULT_CHUNK
    # 負の区間は range で何も作られず、書かれないまま成功になるため、先に拒否する（0 は既定の値として扱う）
    if chunk < 0:
        raise DataOffloadError("区間の長さは正の数にしてください（学習データを退避できません）")
    n = len(tokens)
    need = n * tokens.element_size()
    if reserved_bytes + need > area.limit:
        raise DataOffloadError(f"学習データの退避は約 {need} バイトで、予約の {reserved_bytes} バイトと合わせると退避先の上限 {area.limit} バイトを超えます（spill_limit_bytes を増やすか、データを小さくしてください）")
    written = []
    try:
        for idx, start in enumerate(range(0, n, chunk)):
            name = f"{CHUNK_PREFIX}{idx}"
            area.put(name, _pack(tokens[start : start + chunk]))
            written.append(name)
    except spill.SpillError as e:
        for name in written:  # 途中まで書いた区間は残さない
            _drop(area, name)
        raise DataOffloadError(f"学習データの退避に失敗しました（学習は始めません）: {e}")
    return DataStore(area, n, chunk, tokens.device)


# {"責務":{"DataStore":"退避した学習データを、必要な区間だけ読み戻す。len() は元の語彙の数を返す"},
#  "フィールド":{"area":"spill.SpillArea","_length":"語彙の数","chunk":"区間の長さ","device":"読み戻した語彙を置く装置"}}
class DataStore:
    # {"責務":{"__init__":"退避済みの学習データの情報を保持する（何も読まない）"},
    #  "引数":{"area":"spill.SpillArea","length":"語彙の数","chunk":"区間の長さ","device":"読み戻し先の装置"}}
    def __init__(self, area, length, chunk, device):
        self.area, self._length, self.chunk, self.device = area, length, chunk, device

    # {"責務":{"__len__":"元の語彙の数を返す（退避後も学習の大きさの確認に使えるように）"},"戻り値":{"n":"語彙の数"}}
    def __len__(self):
        return self._length

    # {"責務":{"window":"語彙の範囲 [start, start+length) を、その範囲に重なる区間だけ読んで返す"},
    #  "処理":["範囲が学習データの外なら拒否する","重なる区間を順に読む（cache にあれば読まない）","区間から必要な部分だけ切り出して連結し、装置へ置く"],
    #  "引数":{"start":"先頭の位置","length":"語彙の数","cache":"同じ窓の計算で読んだ区間の辞書（省略時は読むたびに新しく作る）"},
    #  "戻り値":{"tokens":"語彙のテンソル（device 上）"},"副作用":{"ファイル":"退避ファイルを読む（書かない）"},
    #  "エラー":{"DataOffloadError":"範囲の誤り・読み戻しの失敗"}}
    def window(self, start, length, cache=None):
        if cache is None:
            cache = {}
        if start < 0 or length < 0 or start + length > self._length:
            raise DataOffloadError("学習データの読み戻しの範囲が、退避した学習データの外です")
        parts, pos, end = [], start, start + length
        while pos < end:
            idx = pos // self.chunk
            if idx not in cache:
                try:
                    cache[idx] = _unpack(self.area.get(f"{CHUNK_PREFIX}{idx}"))
                except (spill.SpillError, OSError, RuntimeError, EOFError) as e:
                    raise DataOffloadError(f"学習データの読み戻しに失敗しました: {e}")
            base = idx * self.chunk
            take_end = min(end, base + self.chunk)
            parts.append(cache[idx][pos - base : take_end - base])
            pos = take_end
        if not parts:
            return torch.zeros(0, dtype=torch.long, device=self.device)
        return torch.cat(parts).to(self.device)


# {"責務":{"batch_from_store":"退避先から学習の窓を取る。spill.batch と同じ乱数の使い方で同じ位置を選び、必要な区間だけ読む"},
#  "処理":["spill.batch と同じ randint で開始位置を決める","各開始位置について長さ ctx+1 の窓を読み、x と y（1 つずらした正解）に分ける","区間の読み込みは 1 回の窓の計算の中で共有する"],
#  "引数":{"store":"DataStore","ctx":"窓の長さ","size":"件数","gen":"乱数の生成器"},"戻り値":{"x":"入力","y":"1 つずらした正解"},
#  "エラー":{"DataOffloadError":"読み戻しの失敗"}}
def batch_from_store(store, ctx, size, gen):
    starts = torch.randint(0, len(store) - ctx, (size,), generator=gen)
    cache, xs, ys = {}, [], []
    for i in starts.tolist():
        w = store.window(i, ctx + 1, cache)
        xs.append(w[:ctx])
        ys.append(w[1:])
    return torch.stack(xs), torch.stack(ys)


# {"責務":{"make_data_store":"spill_data の印と退避先から、学習データを退避した DataStore を作る。無効なら語彙の列をそのまま返す"},
#  "処理":["enabled が偽なら tokens をそのまま返す（従来どおり）","退避先（hook.area）が無ければ、理由付きで拒否する","重み・勾配の退避より後に、残りの上限へ書く（hook.reserved の合計を予約として見込む）"],
#  "引数":{"enabled":"spill_data の設定値（既定 False）","hook":"spill.CapacityHook か None","tokens":"学習の語彙の列"},
#  "戻り値":{"tokens":"tokens（無効な時）か DataStore（有効な時）"},"副作用":{"ファイル":"有効な時だけ退避先へ data-N を書く"},
#  "エラー":{"DataOffloadError":"印があるのに退避先が使えない時（理由付き。黙って無効にしない）・上限や予約を超える時"}}
def make_data_store(enabled, hook, tokens):
    if not enabled:
        return tokens
    if hook is None or hook.area is None:
        raise DataOffloadError("spill_data には退避先が要ります（spill_dir と spill_limit_bytes を指定し、使える場所か確かめてください）")
    reserved = sum(hook.reserved.values())  # 最適化の状態などの見込み。学習データは残りの上限へ書く
    return put_tokens(hook.area, tokens, reserved_bytes=reserved)
