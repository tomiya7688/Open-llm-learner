# 退避先の最小版（U420）。学習の中間データを、利用者が指定したフォルダの専用サブフォルダへ一時的に退避する。
# {"責務":{"module":"退避先の設定の検査、専用サブフォルダへの原子的な書き込みと読み戻し、上限の強制、終了時の掃除"},
#  "処理":["open_spill: 設定から退避先を開く。無効や使えない時は None と警告を返す","SpillArea: put・get・cleanup","spill_check: 学習を始めずに退避の可否を見積もる（op）"],
#  "副作用":{"ファイル":"指定フォルダの下の専用サブフォルダだけを作り、書き、消す。指定フォルダのほかのファイルは読みも消しもしない"}}
import hashlib
import os
import re
import shutil
import uuid

import atomic_io
import hardware

MARKER = ".spill-marker"  # 専用サブフォルダの目印。これがあるフォルダだけを掃除の対象にする
NAME_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]*$")  # 退避ファイル名。区切り文字と先頭のドットを許さない


# {"責務":{"SpillError":"退避の設定の誤り・上限超過・読み戻しの失敗を表す例外（黙って捨てずに失敗させる）"}}
class SpillError(ValueError):
    pass


# {"責務":{"SpillArea":"専用サブフォルダ 1 つへの退避を扱う。書き込みは原子的で、合計は上限を超えない"},
#  "フィールド":{"root":"専用サブフォルダの絶対パス","limit":"退避の合計の上限（バイト）","sizes":"退避したファイル名ごとのバイト数"}}
class SpillArea:
    # {"責務":{"__init__":"指定フォルダの下へ専用サブフォルダと目印を作る"},
    #  "引数":{"base_dir":"利用者が指定した既存のフォルダ","limit_bytes":"上限（1 以上）","run_id":"学習ごとの名前（省略時は乱数）"},
    #  "副作用":{"ファイル":"base_dir の下に spill-<run_id> と目印を作る"},"エラー":{"SpillError":"サブフォルダが既にある時"}}
    def __init__(self, base_dir, limit_bytes, run_id=None):
        self.limit = limit_bytes
        self.sizes = {}
        self.root = os.path.join(os.path.abspath(base_dir), "spill-" + (run_id or uuid.uuid4().hex[:12]))
        try:
            os.mkdir(self.root)  # 既存なら失敗させ、他の学習の退避と混ざらないようにする
        except FileExistsError:
            raise SpillError(f"退避用のサブフォルダが既にあります: {self.root}")
        atomic_io.atomic_write(os.path.join(self.root, MARKER), b"spill\n")

    # {"責務":{"used":"退避済みの合計バイト数を返す"},"戻り値":{"bytes":"合計バイト数"}}
    def used(self):
        return sum(self.sizes.values())

    # {"責務":{"_path":"退避ファイル名を検査して専用サブフォルダ内のパスにする"},
    #  "引数":{"name":"退避ファイル名"},"戻り値":{"path":"パス"},"エラー":{"SpillError":"名前が安全でない時"}}
    def _path(self, name):
        if not isinstance(name, str) or not NAME_RE.match(name) or name == MARKER:
            raise SpillError(f"退避ファイル名が使えません: {name!r}")
        return os.path.join(self.root, name)

    # {"責務":{"put":"データを原子的に退避する。同じ名前は置き換える"},
    #  "処理":["名前を検査する","置き換え後の合計が上限を超えるなら書かずに失敗する","atomic_write で書く"],
    #  "引数":{"name":"退避ファイル名","data":"bytes"},"副作用":{"ファイル":"専用サブフォルダへ書く"},
    #  "エラー":{"SpillError":"上限超過・名前の誤り・bytes でない・書き込みの失敗"}}
    def put(self, name, data):
        path = self._path(name)
        if not isinstance(data, (bytes, bytearray)):
            raise SpillError("退避するデータは bytes にしてください")
        after = self.used() - self.sizes.get(name, 0) + len(data)
        if after > self.limit:
            raise SpillError(f"退避の上限を超えます: {after} バイト > 上限 {self.limit} バイト（退避を捨てずに停止します）")
        try:
            atomic_io.atomic_write(path, bytes(data))
        except OSError as e:
            raise SpillError(f"退避の書き込みに失敗しました: {e}")
        self.sizes[name] = len(data)

    # {"責務":{"get":"退避したデータを読み戻す"},"引数":{"name":"退避ファイル名"},"戻り値":{"data":"bytes"},
    #  "エラー":{"SpillError":"退避していない名前、または読めない時"}}
    def get(self, name):
        path = self._path(name)
        if name not in self.sizes:
            raise SpillError(f"退避していない名前です: {name}")
        try:
            with open(path, "rb") as f:
                return f.read()
        except OSError as e:
            raise SpillError(f"退避の読み戻しに失敗しました: {e}")

    # {"責務":{"cleanup":"自分が書いたファイルと専用サブフォルダだけを消す"},
    #  "処理":["目印が無ければ何も消さない","記録したファイルと目印を消す","空になったサブフォルダを消す。見知らぬファイルが残れば消さない"],
    #  "戻り値":{"removed":"サブフォルダを消せたら True"},"副作用":{"ファイル":"専用サブフォルダの中身を消す"}}
    def cleanup(self):
        if not os.path.isfile(os.path.join(self.root, MARKER)):
            return False
        for name in list(self.sizes) + [MARKER]:
            try:
                os.remove(os.path.join(self.root, name))
            except FileNotFoundError:
                pass
        self.sizes.clear()
        try:
            os.rmdir(self.root)  # 中身が残っていれば失敗する。再帰削除はしない
            return True
        except OSError:
            return False

    # {"責務":{"__enter__":"with 文の入口"},"戻り値":{"self":"自身"}}
    def __enter__(self):
        return self

    # {"責務":{"__exit__":"with 文の出口で掃除する（例外が出ても消す）"},"戻り値":{"flag":"False（例外は握りつぶさない）"}}
    def __exit__(self, *exc):
        self.cleanup()
        return False


DESIGN_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "docs", "design"))  # 設計書のフォルダ（リポジトリ内）


# {"責務":{"_inside":"path が base と同じか、base の下にあるかを、シンボリックリンクを解かずに絶対パスで比べる"},
#  "引数":{"path":"調べるフォルダ","base":"外側のフォルダ"},"戻り値":{"inside":"同じか下にあれば真。比べられない時は偽"}}
def _inside(path, base):
    a = os.path.normcase(os.path.abspath(path))
    b = os.path.normcase(os.path.abspath(base))
    try:
        return a == b or os.path.commonpath([a, b]) == b
    except ValueError:  # 別のドライブなど、共通の親が無い時は内側ではない
        return False


# {"責務":{"_refuse_protected":"退避先が成果物のフォルダ（cfg の out_dir）か docs/design の中（同じフォルダを含む）なら拒否する"},
#  "処理":["out_dir が文字列で空でなければ、保護するフォルダに足す","退避先がどれかの保護フォルダの内側なら SpillError"],
#  "引数":{"base":"退避先のフォルダ","cfg":"out_dir を読む辞書"},"エラー":{"SpillError":"退避先が保護フォルダの内側の時"}}
def _refuse_protected(base, cfg):
    protected = [DESIGN_DIR]
    out = cfg.get("out_dir")
    if isinstance(out, str) and out:
        protected.append(out)
    for folder in protected:
        if _inside(base, folder):
            raise SpillError(f"退避先を成果物・設計書のフォルダの内側には置けません: {base}")


# {"責務":{"open_spill":"設定から退避先を開く。既定は無効で、使えない退避先は無効にして警告を返す"},
#  "処理":["spill_dir が空なら無効","型を検査する（誤りは失敗）","退避先が成果物のフォルダ（out_dir）か docs/design の内側なら拒否する","フォルダが無い・フォルダでない・書けない時は無効にして警告","上限が 0 以下なら無効にして警告"],
#  "引数":{"cfg":"spill_dir（文字列・既定 空）と spill_limit_bytes（整数・既定 0）を読む辞書"},
#  "戻り値":{"area_warnings":"(SpillArea か None, 警告の一覧)"},"副作用":{"ファイル":"有効な時だけ専用サブフォルダを作る"},
#  "エラー":{"SpillError":"型の誤り・上限が空き容量を超える時・退避先が成果物のフォルダか docs/design の内側の時"}}
def open_spill(cfg):
    base = cfg.get("spill_dir", "")
    limit = cfg.get("spill_limit_bytes", 0)
    if not isinstance(base, str):
        raise SpillError("spill_dir は文字列にしてください")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise SpillError("spill_limit_bytes は 0 以上の整数にしてください")
    if base == "":
        return None, []
    _refuse_protected(base, cfg)
    if not os.path.isdir(base):
        return None, [f"退避先がフォルダとして存在しないため、退避を無効にしました: {base}"]
    if not os.access(base, os.W_OK | os.X_OK):
        return None, [f"退避先に書けないため、退避を無効にしました: {base}"]
    if limit == 0:
        return None, ["spill_limit_bytes が 0 のため、退避を無効にしました"]
    free = shutil.disk_usage(base).free
    if free < limit:
        raise SpillError(f"退避先の空き {free} バイトが上限 {limit} バイトを下回ります。学習を始めません")
    return SpillArea(base, limit), []


# {"責務":{"overflow_bytes":"設定の必要量のうち、利用可能な量の margin 倍に入らない分を概算する"},
#  "引数":{"cfg":"学習設定","hw":"detect の結果の形","margin":"使ってよい割合"},
#  "戻り値":{"bytes":"退避が要る概算バイト数（入る時と資源が読めない時は 0）"}}
def overflow_bytes(cfg, hw, margin=0.8):
    vram = hw.get("vram_bytes") or 0
    avail = vram if (vram > 0 and cfg.get("device") != "cpu") else hw.get("ram_bytes")
    if not avail:
        return 0
    return max(0, hardware.estimate_train_bytes(cfg) - int(avail * margin))


# {"責務":{"spill_check":"学習を始めずに、退避の設定が使えるか・必要量が上限に収まるかを見積もる（op: spill_check の本体）"},
#  "処理":["open_spill で検査し、作ったサブフォルダはすぐ掃除する","退避が有効なら overflow_bytes を上限と比べる"],
#  "引数":{"req":"学習設定と spill_dir・spill_limit_bytes","hw":"機器情報（省略時は detect）"},
#  "戻り値":{"result":"enabled・dir・limit_bytes・need_bytes・warnings・slow_note を持つ辞書"},
#  "副作用":{"ファイル":"確認のためサブフォルダを作って直ちに消す"},
#  "エラー":{"SpillError":"必要量が上限を超える時、または設定の誤り"}}
def spill_check(req, hw=None):
    area, warnings = open_spill(req)
    hw = hw if hw is not None else hardware.detect()
    need = overflow_bytes(req, hw)
    enabled = area is not None
    if enabled:
        area.cleanup()
        if need > req["spill_limit_bytes"]:
            raise SpillError(f"退避が約 {need} バイト要る見込みですが、上限 {req['spill_limit_bytes']} バイトを超えます（概算）")
    elif need > 0:
        warnings.append("機器に入らない見込みですが、退避は無効です（hardware_check の代替案を確認してください）")
    return {"enabled": enabled, "dir": req.get("spill_dir", ""), "limit_bytes": req.get("spill_limit_bytes", 0),
            "need_bytes": need, "warnings": warnings,
            "slow_note": "退避を使うと大幅に遅くなります（倍率は未測定）" if enabled else ""}


# {"責務":{"CapacityHook":"保存（チェックポイント・成果物）の直前に、退避先の空きと上限を確かめ、書く先を決める（U474）。学習は止めず、警告だけを返す"},
#  "フィールド":{"default_dir":"既存の保存先（退避が使えない時の書き込み先）","area":"開いた退避先（無効なら None）","reserved":"保存の種類ごとの見込みバイト数（同じ種類は置き換え）","warned":"出した警告（同じ警告は繰り返さない）","pending":"開く時に出た警告（最初の確認で返す）"},
#  "補足":["退避先が無い・書けない・設定が誤りの時は、保存を止めず既存の保存先に書き、その旨を警告に入れる","上限か空きを超える時も、止めずに既存の保存先へ書き、警告を出す"]}
class CapacityHook:
    # {"責務":{"__init__":"退避の設定を開く。設定の誤りや使えない退避先は、警告にして退避なしで続ける"},
    #  "引数":{"cfg":"spill_dir・spill_limit_bytes を読む辞書","default_dir":"既存の保存先","run_id":"退避先のサブフォルダ名（省略時は乱数）"},
    #  "副作用":{"ファイル":"退避が有効な時だけ、退避先に専用サブフォルダを作る"}}
    def __init__(self, cfg, default_dir, run_id=None):
        self.default_dir = default_dir
        self.reserved = {}
        self.warned = set()
        self.pending = []
        self.plan = None  # 退避の順（apply_order が設定する）
        self.area = None
        try:
            area, warnings = open_spill(dict(cfg))
        except SpillError as e:  # 設定の誤り・空き不足でも学習は止めない
            area, warnings = None, [str(e)]
        if area is not None and run_id is not None:  # run_id の指定は、専用サブフォルダを作り直して反映する
            area.cleanup()
            try:
                area = SpillArea(os.path.dirname(area.root), area.limit, run_id)
            except SpillError as e:
                area, warnings = None, [str(e)]
        self.area = area
        if area is None and cfg.get("spill_dir", "") not in ("", None):
            warnings = warnings + ["退避先が使えないため、保存は既存の保存先に書きます"]
        self.pending = warnings

    # {"責務":{"_new":"まだ出していない警告だけを返す"},"引数":{"messages":"警告の一覧"},"戻り値":{"new":"新しい警告の一覧"}}
    def _new(self, messages):
        new = [m for m in messages if m not in self.warned]
        self.warned.update(new)
        return new

    # {"責務":{"before_save":"保存の直前に呼び、書く先のフォルダと警告を返す"},
    #  "処理":["退避が無効なら既存の保存先を返す（開く時の警告を最初の 1 回だけ付ける）","同じ種類の見込みを置き換えた合計が上限を超える、または空きが足りない時は、警告を出して既存の保存先を返す","収まる時は退避先の専用サブフォルダを返す"],
    #  "引数":{"kind":"保存の種類（checkpoint・artifact など）","need_bytes":"書く見込みのバイト数（0 以上）"},
    #  "戻り値":{"target_warnings":"{dir: 書く先, spilled: 退避先に書くか, warnings: 新しい警告の一覧}"},
    #  "副作用":{"外部":"退避先の空きを調べる（ファイルは書かない）"}}
    def before_save(self, kind, need_bytes):
        warnings, pending, self.pending = [], self.pending, []
        warnings += pending
        if self.area is None:
            return {"dir": self.default_dir, "spilled": False, "warnings": self._new(warnings)}
        after = sum(v for k, v in self.reserved.items() if k != kind) + need_bytes
        try:
            free = shutil.disk_usage(self.area.root).free
        except OSError as e:
            free = None
            warnings.append(f"退避先の空きを調べられません（{e}）。保存は既存の保存先に書きます")
        if free is not None and need_bytes > free:
            warnings.append(f"退避先の空き {free} バイトが、{kind} の見込み {need_bytes} バイトに足りません。保存は既存の保存先に書きます")
        elif free is not None and after > self.area.limit:
            warnings.append(f"退避の上限 {self.area.limit} バイトを超える見込み（{after} バイト）です。保存は既存の保存先に書きます")
        elif free is not None:
            self.reserved[kind] = need_bytes
            return {"dir": self.area.root, "spilled": True, "warnings": self._new(warnings)}
        self.reserved.pop(kind, None)
        return {"dir": self.default_dir, "spilled": False, "warnings": self._new(warnings)}


# {"責務":{"spill_parts":"学習に要るバイト数を、退避の対象ごとに分けて概算する（純粋関数）"},
#  "処理":["重み: パラメータ × 4 バイト、最適化の状態: 重みの 2 倍、勾配: 重みと同じ","活性化: hardware.estimate_train_bytes の残り","データ: 退避できる分として data_bytes を別に数える（重みなどには含めない）"],
#  "引数":{"cfg":"学習設定","data_bytes":"退避できるデータの概算バイト数（既定 0）"},
#  "戻り値":{"parts":"optimizer・data・weights_grads・activations のバイト数の辞書"}}
def spill_parts(cfg, data_bytes=0):
    params = hardware._param_count(cfg) * 4  # 概算: float32 は 4 バイト
    total = hardware.estimate_train_bytes(cfg)
    return {"optimizer": 2 * params, "data": max(0, int(data_bytes)), "weights_grads": 2 * params,
            "activations": max(0, total - 4 * params)}


# {"責務":{"plan_spill_order":"退避の順（最適化の状態、データ、重み・勾配）を決める純粋関数。活性化は退避せず再計算に回す（設計: user-profiles.md の退避先 §1）"},
#  "処理":["必要量が利用可能量の margin 倍に入るなら、退避なし","入らない間、optimizer、data、weights_grads の順に 1 つずつ退避に足す。前の項目で入れば後は足さない","全部足しても入らない時は fits を偽にし、recompute を真にする（活性化は勾配チェックポイントで減らす）"],
#  "引数":{"parts":"spill_parts の形の辞書","avail_bytes":"利用可能なバイト数（読めない時は None か 0）","margin":"使ってよい割合（既定 0.8）"},
#  "戻り値":{"plan":"order（退避する対象の一覧）・spill_bytes（退避の合計）・fits・recompute を持つ辞書"},
#  "補足":["資源が読めない時は退避なしで fits を真にする（check_fits と同じく止めない）","同じ入力には常に同じ結果を返し、ファイルや機器に触れない"]}
def plan_spill_order(parts, avail_bytes, margin=0.8):
    if not avail_bytes:
        return {"order": [], "spill_bytes": 0, "fits": True, "recompute": False}
    budget = int(avail_bytes * margin)
    need = sum(parts.values())
    order, spilled = [], 0
    for key in SPILL_ORDER:
        if need - spilled <= budget:
            break
        if parts.get(key, 0) <= 0:
            continue  # 大きさ 0 の対象は退避しても意味がないので飛ばす
        order.append(key)
        spilled += parts[key]
    fits = need - spilled <= budget
    return {"order": order, "spill_bytes": spilled, "fits": fits, "recompute": not fits}


SPILL_ORDER = ("optimizer", "data", "weights_grads")  # 退避の順。活性化は退避しない


# {"責務":{"plan_for_cfg":"設定と機器から退避の順を決める（機器の読み取りだけを行い、判断は plan_spill_order に任せる）"},
#  "引数":{"cfg":"学習設定","hw":"hardware.detect の結果の形（省略時は detect）","data_bytes":"退避できるデータのバイト数"},
#  "戻り値":{"plan":"plan_spill_order の結果"},"副作用":{"外部":"hw 省略時は機器の資源を読む"}}
def plan_for_cfg(cfg, hw=None, data_bytes=0):
    hw = hw if hw is not None else hardware.detect()
    vram = hw.get("vram_bytes") or 0
    avail = vram if (vram > 0 and cfg.get("device") != "cpu") else hw.get("ram_bytes")
    return plan_spill_order(spill_parts(cfg, data_bytes), avail)


# {"責務":{"apply_order":"退避の順を CapacityHook に適用する。退避が要るのに行えない時は、黙らず SpillError で止める"},
#  "処理":["順が空なら何もしない","退避先が無い、順の合計が上限を超える、全部退避しても入らない、重み・勾配の退避が要る（未実装）時は SpillError","通れば hook.plan に順を記録し、最適化の状態の分を reserved に見込む"],
#  "引数":{"hook":"CapacityHook","plan":"plan_spill_order の結果","parts":"spill_parts の形の辞書（見込みの計算に使う）","weights_ok":"真なら重み・勾配の退避を許す（U722。既定 False は従来どおり拒否）"},
#  "戻り値":{"order":"適用した退避の順（空なら退避なし）"},"副作用":{"状態":"hook.plan と hook.reserved を更新する"},
#  "エラー":{"SpillError":"退避先が無い・上限超過・入らない・重み・勾配の退避が要る時"}}
def apply_order(hook, plan, parts, weights_ok=False):
    order = plan["order"]
    hook.plan = plan
    if not order:
        return []
    if hook.area is None:
        raise SpillError("機器に入らない見込みで退避が要りますが、退避先が使えません（spill_dir と spill_limit_bytes を確かめてください）")
    if plan["spill_bytes"] > hook.area.limit:
        raise SpillError(f"退避が約 {plan['spill_bytes']} バイト要る見込みですが、上限 {hook.area.limit} バイトを超えます")
    if "weights_grads" in order and not weights_ok:
        raise SpillError("最適化の状態とデータの退避でも入りません。重み・勾配の退避は weights_offload: true の時だけ使えるため、学習を始めません")
    if not plan["fits"]:
        raise SpillError("退避を尽くしても入りません。モデルかバッチを小さくするか、勾配チェックポイントを使ってください")
    if "optimizer" in order:
        hook.reserved["optimizer"] = parts["optimizer"]  # 最適化の状態の分を、退避の上限へ見込む
    return list(order)


# {"責務":{"owner_of":"学習の保存先から、同じ学習を見分ける印（owner）を決める純粋関数（U722）"},
#  "引数":{"out_dir":"学習の保存先"},"戻り値":{"owner":"12 桁の 16 進文字列"}}
def owner_of(out_dir):
    return hashlib.sha256(os.path.abspath(out_dir).encode("utf-8")).hexdigest()[:12]


# {"責務":{"cleanup_stale":"異常終了で残った、同じ学習（owner が一致）の古い退避サブフォルダだけを消す（U722）"},
#  "処理":["base_dir 直下の spill-<owner>-<run> という名前で、目印があるフォルダだけを見る","run が今回の run_id と同じもの、owner が違うもの、名前の形が違うものは消さない","中の通常ファイルと目印だけを消し、サブフォルダは再帰削除せず、空になれば rmdir する"],
#  "引数":{"base_dir":"退避先のフォルダ","owner":"owner_of の結果","keep_run_id":"今回の run_id（owner を除いた部分）。このフォルダは消さない"},
#  "戻り値":{"removed":"消したサブフォルダ名の一覧"},"副作用":{"ファイル":"古い退避サブフォルダの中身を消す"}}
def cleanup_stale(base_dir, owner, keep_run_id=None):
    removed = []
    try:
        names = sorted(os.listdir(base_dir))
    except OSError:
        return removed
    prefix = f"spill-{owner}-"
    for name in names:
        if not name.startswith(prefix) or name == prefix + (keep_run_id or "\0"):
            continue
        root = os.path.join(base_dir, name)
        if os.path.islink(root) or not os.path.isfile(os.path.join(root, MARKER)):
            continue
        for f in os.listdir(root):
            p = os.path.join(root, f)
            if os.path.isfile(p) and not os.path.islink(p):
                os.remove(p)
        try:
            os.rmdir(root)
            removed.append(name)
        except OSError:
            pass
    return removed
