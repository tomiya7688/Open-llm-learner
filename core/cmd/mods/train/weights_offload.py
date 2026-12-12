# 重み・勾配の退避と読み戻し（U722）。既存の spill.SpillArea を使い、反復の合間だけ重みと勾配をメモリから外す。
# {"責務":{"module":"モデルの重みと勾配を退避先へ書いてメモリから外し、次の反復の前に読み戻す。既定は無効で、weights_offload: true の時だけ trainer が使う"},
#  "処理":["WeightsOffloader.offload: 全部書けた後で初めてメモリの重み・勾配を外す","WeightsOffloader.restore: 全部読めて検査した後で初めて戻す","make_weights_offloader: 印と退避先から退避器を作る。印があるのに退避先が無ければ拒否する"],
#  "副作用":{"ファイル":"SpillArea の専用サブフォルダへ weights-N・grads-N を書く"},
#  "補足":["退避中のパラメータは空のテンソルを指すため、offload と restore の間は forward を呼ばない","最適化器の状態は引数の同一性で引くので、読み戻しは同じテンソルオブジェクトの data を入れ替える"]}
import io

import torch

import spill

WEIGHT_PREFIX = "weights-"  # 重みの退避ファイル名の先頭
GRAD_PREFIX = "grads-"  # 勾配の退避ファイル名の先頭


# {"責務":{"WeightsOffloadError":"重み・勾配の退避の誤り（退避先が無い・書き込みや読み戻しの失敗）を表す例外"}}
class WeightsOffloadError(spill.SpillError):
    pass


# {"責務":{"_pack":"テンソルを CPU 上の bytes にする"},"引数":{"t":"torch.Tensor"},"戻り値":{"data":"bytes"}}
def _pack(t):
    buf = io.BytesIO()
    torch.save(t.detach().cpu(), buf)
    return buf.getvalue()


# {"責務":{"_unpack":"bytes をテンソルに戻す"},"引数":{"data":"bytes"},"戻り値":{"tensor":"torch.Tensor（CPU 上）"}}
def _unpack(data):
    return torch.load(io.BytesIO(data), map_location="cpu", weights_only=True)


# {"責務":{"WeightsOffloader":"モデルの全パラメータの値と勾配を、退避先へ書き、読み戻す"},
#  "フィールド":{"params":"パラメータの一覧","area":"spill.SpillArea","offloaded":"退避中なら真","_meta":"退避中の (device, dtype, 勾配の有無) の一覧"}}
class WeightsOffloader:
    # {"責務":{"__init__":"入力を検査して保持する（何も退避しない）"},
    #  "引数":{"model":"torch.nn.Module","area":"spill.SpillArea"},"エラー":{"WeightsOffloadError":"型の誤り・パラメータが無い"}}
    def __init__(self, model, area):
        if not isinstance(area, spill.SpillArea):
            raise WeightsOffloadError("area は SpillArea にしてください")
        self.params = list(model.parameters())
        if not self.params:
            raise WeightsOffloadError("退避するパラメータがありません")
        self.area, self.offloaded, self._meta = area, False, []

    # {"責務":{"offload":"重みと勾配を退避し、メモリから外す。1 つでも書けなければ元のまま残す"},
    #  "処理":["全部を bytes にして put する（この間メモリは変えない）","全部書けた後で data を空にし、grad を外す","退避中なら何もしない"],
    #  "戻り値":{"count":"退避したパラメータ数（退避中の呼び出しは 0）"},"副作用":{"ファイル":"退避ファイルを書く","状態":"成功時だけ p.data と p.grad を空にする"},
    #  "エラー":{"WeightsOffloadError":"書き込みの失敗・上限超過（メモリの値は残る）"}}
    def offload(self):
        if self.offloaded:
            return 0
        meta = []
        try:
            for i, p in enumerate(self.params):
                self.area.put(f"{WEIGHT_PREFIX}{i}", _pack(p.data))
                has_grad = p.grad is not None
                if has_grad:
                    self.area.put(f"{GRAD_PREFIX}{i}", _pack(p.grad))
                meta.append((p.data.device, has_grad))
        except spill.SpillError as e:
            raise WeightsOffloadError(f"重み・勾配の退避に失敗しました（メモリの値はそのままです）: {e}")
        for p in self.params:
            p.data = torch.empty(0, dtype=p.data.dtype)
            p.grad = None
        self._meta, self.offloaded = meta, True
        return len(self.params)

    # {"責務":{"restore":"退避した重みと勾配を戻す。1 つでも読めなければ何も変えない"},
    #  "処理":["全部を読んで検査する（この間メモリは変えない）","全部読めた後で data と grad を入れ替える","退避していなければ何もしない"],
    #  "戻り値":{"count":"戻したパラメータ数"},"副作用":{"状態":"成功時だけ p.data と p.grad を戻す"},
    #  "エラー":{"WeightsOffloadError":"読み戻しの失敗（退避ファイルとメモリの状態は変えない）"}}
    def restore(self):
        if not self.offloaded:
            return 0
        loaded = []
        try:
            for i, (device, has_grad) in enumerate(self._meta):
                w = _unpack(self.area.get(f"{WEIGHT_PREFIX}{i}")).to(device)
                g = _unpack(self.area.get(f"{GRAD_PREFIX}{i}")).to(device) if has_grad else None
                loaded.append((w, g))
        except (spill.SpillError, OSError, RuntimeError, EOFError) as e:
            raise WeightsOffloadError(f"重み・勾配の読み戻しに失敗しました: {e}")
        for p, (w, g) in zip(self.params, loaded):
            p.data = w
            p.grad = g
        self.offloaded = False
        return len(self.params)


# {"責務":{"make_weights_offloader":"opt-in の印と退避先から、学習中に使う WeightsOffloader を作る。無効なら None"},
#  "引数":{"enabled":"weights_offload の設定値（既定 False）","hook":"spill.CapacityHook か None","model":"torch.nn.Module"},
#  "戻り値":{"offloader":"WeightsOffloader か None（印が無い時）"},
#  "エラー":{"WeightsOffloadError":"印があるのに退避先が使えない時（理由付き。黙って無効にしない）"}}
def make_weights_offloader(enabled, hook, model):
    if not enabled:
        return None
    if hook is None or hook.area is None:
        raise WeightsOffloadError("weights_offload には退避先が要ります（spill_dir と spill_limit_bytes を指定し、使える場所か確かめてください）")
    return WeightsOffloader(model, hook.area)
