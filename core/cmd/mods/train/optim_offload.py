# 最適化の状態の層ごとの退避と読み戻し（U584）。Adam などの運動量・分散を、実行中に一時ファイルへ退避し、必要な時に戻す。
# {"責務":{"module":"最適化の状態を層ごとに spill.SpillArea へ退避し、読み戻して退避前と一致させる。trainer への接続はこの単位に含めない"},
#  "処理":["layers_from_model: モデルを層（モジュール）ごとの引数の組に分ける","OptimOffloader.offload: 層ごとに退避し、全部書けた後で初めてメモリの状態を外す","OptimOffloader.restore: 全部読めた後で初めて状態を戻す"],
#  "副作用":{"ファイル":"SpillArea の専用サブフォルダへ書く（SpillArea.cleanup で消える）"},
#  "補足":["書き込みが 1 つでも失敗したら、メモリの状態は 1 つも外さない","読み戻しが 1 つでも失敗したら、メモリの状態は 1 つも変えず、退避ファイルも残す"]}
import io
import re

import torch

import spill

PREFIX = "optim-"  # 退避ファイル名の先頭
_BAD_RE = re.compile(r"[^A-Za-z0-9_.-]")  # 退避ファイル名に使えない文字


# {"責務":{"OptimOffloadError":"最適化の状態の退避・読み戻しの誤り（入力の誤り・書き込みや読み戻しの失敗）を表す例外"}}
class OptimOffloadError(spill.SpillError):
    pass


# {"責務":{"layers_from_model":"モデルの引数を、層（直接の親モジュールの名前）ごとに分ける"},
#  "処理":["named_parameters を名前の最後の . で分け、前半を層名とする","層名が空（直下の引数）なら root とする"],
#  "引数":{"model":"torch.nn.Module"},"戻り値":{"layers":"層名から引数の一覧への辞書"}}
def layers_from_model(model):
    layers = {}
    for name, p in model.named_parameters():
        layer = name.rpartition(".")[0] or "root"
        layers.setdefault(layer, []).append(p)
    return layers


# {"責務":{"OptimOffloader":"1 つの最適化器の状態を層ごとに退避し、読み戻す"},
#  "フィールド":{"optimizer":"torch.optim.Optimizer","area":"spill.SpillArea","layers":"層名から引数の一覧への辞書","offloaded":"退避済みの層名の一覧（退避順）"}}
class OptimOffloader:
    # {"責務":{"__init__":"入力を検査して保持する（何も退避しない）"},
    #  "引数":{"optimizer":"torch.optim.Optimizer","area":"SpillArea","layers":"層名（空でない文字列）から引数の一覧への辞書。引数は最適化器の管理下で、層をまたいで重複しない"},
    #  "エラー":{"OptimOffloadError":"型の誤り・層名の誤り・最適化器に無い引数・重複"}}
    def __init__(self, optimizer, area, layers):
        if not isinstance(optimizer, torch.optim.Optimizer):
            raise OptimOffloadError("optimizer は torch.optim.Optimizer にしてください")
        if not isinstance(area, spill.SpillArea):
            raise OptimOffloadError("area は SpillArea にしてください")
        if not isinstance(layers, dict) or not layers:
            raise OptimOffloadError("layers は空でない辞書にしてください")
        managed = {id(p) for g in optimizer.param_groups for p in g["params"]}
        seen, files = set(), {}
        for name, params in layers.items():
            if not isinstance(name, str) or not name:
                raise OptimOffloadError(f"層名が使えません: {name!r}")
            fname = PREFIX + _BAD_RE.sub("_", name)
            if fname in files:
                raise OptimOffloadError(f"層名が退避ファイル名で衝突します: {name!r}")
            files[fname] = name
            if not isinstance(params, (list, tuple)):
                raise OptimOffloadError(f"層 {name} の引数は list にしてください")
            for p in params:
                if id(p) not in managed:
                    raise OptimOffloadError(f"層 {name} に最適化器の管理外の引数があります")
                if id(p) in seen:
                    raise OptimOffloadError(f"引数が複数の層で重複しています（層 {name}）")
                seen.add(id(p))
        self.optimizer, self.area = optimizer, area
        self.layers = {n: list(ps) for n, ps in layers.items()}
        self._files = {n: PREFIX + _BAD_RE.sub("_", n) for n in layers}
        self.offloaded = []

    # {"責務":{"_pack":"1 層の状態を bytes にする（位置で並べ、無い引数は None）"},
    #  "引数":{"params":"層の引数の一覧"},"戻り値":{"data":"bytes か、状態が空なら None"}}
    def _pack(self, params):
        states = [self.optimizer.state.get(p) for p in params]
        if not any(states):
            return None
        buf = io.BytesIO()
        torch.save([None if not s else dict(s) for s in states], buf)
        return buf.getvalue()

    # {"責務":{"offload":"状態のある層を退避し、メモリから外す。1 層でも書けなければ元の状態をそのまま残す"},
    #  "処理":["全層を bytes にする（この間メモリの状態は変えない）","順に area.put で書く","全部書けた後で、退避した層の状態を optimizer.state から外す"],
    #  "引数":{"names":"退避する層名の一覧（省略時は全層。U602 で層ごとの呼び出しに使う）"},
    #  "戻り値":{"names":"今回退避した層名の一覧（状態が空なら空）"},"副作用":{"ファイル":"退避ファイルを書く","状態":"成功時だけ optimizer.state を減らす"},
    #  "エラー":{"OptimOffloadError":"書き込みの失敗・上限超過（退避前の状態は残る）"}}
    def offload(self, names=None):
        packed = {n: self._pack(ps) for n, ps in self.layers.items()
                  if n not in self.offloaded and (names is None or n in names)}
        packed = {n: d for n, d in packed.items() if d is not None}
        try:
            for n, data in packed.items():
                self.area.put(self._files[n], data)
        except spill.SpillError as e:
            raise OptimOffloadError(f"最適化の状態の退避に失敗しました。メモリの状態は変えていません: {e}") from e
        for n in packed:  # ここまで来たら全部書けている。初めて状態を外す
            for p in self.layers[n]:
                self.optimizer.state.pop(p, None)
        self.offloaded.extend(packed)
        return list(packed)

    # {"責務":{"restore":"退避した層の状態を読み戻して optimizer.state へ戻す。1 層でも読めなければ何も変えない"},
    #  "処理":["全層を読んで復元する（この間 optimizer.state は変えない）","引数の device へ移す","全部読めた後で optimizer.state へ入れ、退避済みの記録を空にする"],
    #  "戻り値":{"names":"戻した層名の一覧"},"副作用":{"状態":"成功時だけ optimizer.state を増やす"},
    #  "エラー":{"OptimOffloadError":"読み戻しの失敗・内容の不整合（退避ファイルは残す）"}}
    def restore(self):
        loaded = {}
        for n in self.offloaded:
            params = self.layers[n]
            try:
                data = self.area.get(self._files[n])
                states = torch.load(io.BytesIO(data), map_location="cpu", weights_only=True)
            except Exception as e:  # SpillError・不正な内容のどちらも同じ扱いにする
                raise OptimOffloadError(f"層 {n} の読み戻しに失敗しました。状態は変えていません: {e}") from e
            if not isinstance(states, list) or len(states) != len(params):
                raise OptimOffloadError(f"層 {n} の退避内容が引数の数と合いません")
            loaded[n] = [None if s is None else
                         {k: (v.to(p.device) if torch.is_tensor(v) else v) for k, v in s.items()}
                         for s, p in zip(states, params)]
        for n, states in loaded.items():
            for p, s in zip(self.layers[n], states):
                if s is not None:
                    self.optimizer.state[p] = s
        names, self.offloaded = list(self.offloaded), []
        return names


# {"責務":{"offload_by_order":"apply_order が返した退避の順に最適化の状態があれば、層ごとに 1 回ずつ offload を呼ぶ（U602）"},
#  "処理":["順に optimizer が無ければ何もしない","層名の順に offload(names=[層名]) を呼び、退避できた層名を集める"],
#  "引数":{"offloader":"OptimOffloader","order":"spill.apply_order の戻り値"},"戻り値":{"names":"退避した層名の一覧"},
#  "副作用":{"ファイル":"層ごとに退避ファイルを書く","状態":"退避した層の optimizer.state を外す"},"エラー":{"OptimOffloadError":"offload の失敗（その層の状態は残る）"}}
def offload_by_order(offloader, order):
    if "optimizer" not in order:
        return []
    done = []
    for name in list(offloader.layers):
        done += offloader.offload(names=[name])
    return done


# {"責務":{"make_offloader":"opt-in の印と適用済みの順から、学習中に使う OptimOffloader を作る。要らなければ None"},
#  "引数":{"enabled":"optim_offload の設定値（既定 False）","hook":"spill.CapacityHook か None","applied":"apply_order の戻り値","model":"torch.nn.Module","opt":"torch.optim.Optimizer"},
#  "戻り値":{"offloader":"OptimOffloader か None（印が無い・退避先が無い・順に optimizer が無い時）"}}
def make_offloader(enabled, hook, applied, model, opt):
    if not enabled or hook is None or hook.area is None or "optimizer" not in (applied or []):
        return None
    return OptimOffloader(opt, hook.area, layers_from_model(model))
