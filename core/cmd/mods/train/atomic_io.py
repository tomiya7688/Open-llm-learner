# 成果物を一時ファイル経由で原子的に保存する共通関数（U373）。
# {"責務":{"module":"同じフォルダへ一時ファイルを書き、完了後に os.replace で本来の名前へ置き換える（途中で落ちても壊れた成果物を残さない）"},
#  "処理":["bytes または書き込み関数の内容を一時ファイルへ書く","flush と fsync の後に os.replace で置き換える","失敗時は一時ファイルを消して例外を再送出する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"対象と同じフォルダに一時ファイルを作り、成功時は対象を置き換え、失敗時は何も残さない"}}
import json
import os
import shutil
import tempfile
import time


# {"責務":{"atomic_write":"内容を一時ファイルへ書き、完了後に path へ原子的に置き換える"},
#  "処理":["同じフォルダに一時ファイルを作る","content が bytes ならそのまま、関数なら一時ファイルのバイナリ書き込み先を渡して呼ぶ","fsync して os.replace する","例外時は一時ファイルを消して再送出する"],
#  "引数":{"path":"保存先のパス","content":"bytes、または 書き込み先ファイル（バイナリ）を受け取る関数"},
#  "戻り値":{"型":"なし"},"副作用":{"ファイル":"path を置き換える。失敗時は path を変えず一時ファイルも残さない"},
#  "エラー":{"例外":"書き込み関数や OS 由来の例外をそのまま送出する"}}
def atomic_write(path, content):
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=os.path.basename(path) + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            if isinstance(content, (bytes, bytearray)):
                f.write(content)
            else:
                content(f)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o666 & ~_umask())  # mkstemp は 0600 で作るため、通常の open と同じ権限にそろえる
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except FileNotFoundError:
            pass
        raise


# {"責務":{"_umask":"現在の umask を読む"},"戻り値":{"型":"整数の umask"}}
def _umask():
    old = os.umask(0)
    os.umask(old)
    return old


# {"責務":{"atomic_write_json":"json.dump と同じ形式（UTF-8）で JSON を原子的に保存する"},
#  "引数":{"path":"保存先のパス","obj":"保存する値","kwargs":"json.dumps へ渡す引数（indent・sort_keys・ensure_ascii など）"},
#  "戻り値":{"型":"なし"},"副作用":{"ファイル":"path を原子的に置き換える"}}
def atomic_write_json(path, obj, **kwargs):
    atomic_write(path, json.dumps(obj, **kwargs).encode("utf-8"))


# {"責務":{"atomic_torch_save":"torch.save の結果を原子的に保存する"},
#  "引数":{"obj":"保存するオブジェクト","path":"保存先のパス"},
#  "戻り値":{"型":"なし"},"副作用":{"ファイル":"path を原子的に置き換える"}}
def atomic_torch_save(obj, path):
    import torch
    atomic_write(path, lambda f: torch.save(obj, f))


# {"責務":{"_stage":"内容を fsync まで済ませた一時ファイルへ書き、そのパスを返す（置き換えはしない）"},
#  "引数":{"path":"最終的な保存先のパス（一時ファイルの置き場と名前に使う）","content":"bytes、または書き込み先ファイル（バイナリ）を受け取る関数"},
#  "戻り値":{"tmp":"書き終えた一時ファイルのパス"},"副作用":{"ファイル":"同じフォルダに一時ファイルを作る。失敗時は消して例外を再送出する"}}
def _stage(path, content):
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=os.path.basename(path) + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            if isinstance(content, (bytes, bytearray)):
                f.write(content)
            else:
                content(f)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o666 & ~_umask())
    except BaseException:
        _remove(tmp)
        raise
    return tmp


# {"責務":{"_remove":"ファイルを消す（無ければ何もしない）"},"引数":{"path":"消すパス"},"戻り値":{"型":"なし"}}
def _remove(path):
    try:
        os.remove(path)
    except FileNotFoundError:
        pass


# {"責務":{"atomic_write_group":"複数のファイルを一組として保存する（model.pt と config.json のように、新旧が混ざってはいけない組）"},
#  "処理":["全ファイルを先に一時ファイルへ書き切る（ここで失敗しても既存の組は無傷）","既存の各ファイルを、置き換えの前にハードリンク（できなければコピー）で退避する","順に os.replace する","途中の置き換えで例外が出たら、置き換え済みを退避から戻し、元に無かったファイルは消し、一時ファイルを消して再送出する","成功したら退避を消す"],
#  "引数":{"items":"(保存先のパス, 内容) の並び。内容は bytes または書き込み関数。置き換えはこの順に行う（読み込み側が最後に見るファイルを最後に置く）"},
#  "戻り値":{"型":"なし"},
#  "副作用":{"ファイル":"全ての保存先を置き換える。例外時は全てを元の状態に戻す（元の内容か、元から無い状態）"},
#  "エラー":{"例外":"書き込み関数や OS 由来の例外をそのまま送出する"},
#  "補足":"置き換えの最中にプロセスが強制終了すると、数個の rename の間だけ新旧が混ざりうる（例外では必ず戻る）。この窓は個々のファイルの書き込み時間ではなく rename の数回分に縮めてある"}
def atomic_write_group(items):
    items = list(items)
    staged = []  # (保存先, 一時ファイル)
    try:
        for path, content in items:
            staged.append((path, _stage(path, content)))
    except BaseException:
        for _, tmp in staged:
            _remove(tmp)
        raise
    backups = {}  # 保存先 -> 退避先（元から無かったファイルは None）
    done = []  # 置き換え済みの保存先
    try:
        for path, _ in staged:
            if os.path.exists(path):
                bak = f"{path}.bak-{os.getpid()}"
                try:
                    os.link(path, bak)
                except OSError:
                    shutil.copy2(path, bak)
                backups[path] = bak
            else:
                backups[path] = None
        for path, tmp in staged:
            os.replace(tmp, path)
            done.append(path)
    except BaseException:
        for path in done:  # 置き換え済みを元へ戻す
            if backups.get(path):
                os.replace(backups[path], path)
            else:
                _remove(path)
        for path, tmp in staged:
            _remove(tmp)
            if backups.get(path):
                _remove(backups[path])
        raise
    for bak in backups.values():
        if bak:
            _remove(bak)


# {"責務":{"atomic_save_model_pair":"model.pt と config.json を一組として原子的に保存する（読み込み側の形式・ファイル名は変えない）"},
#  "処理":["generation が偽（既定）なら従来どおり extra・model.pt・config.json の順に atomic_write_group で置き換える","generation が真なら、世代つきの重み model-<世代>.pt を先に書き、config.json に generation を入れて、組を置き換え、古い世代の重みを消す（U517）"],
#  "引数":{"out_dir":"成果物のフォルダ","weights":"model.pt へ書く state_dict など（torch.save の対象）","config":"config.json へ書く辞書（generation が真の時は新しい辞書にして generation を足す。元は変えない）","extra":"同じ組に入れる (ファイル名, bytes) の並び（省略可。tokenizer.json など）","json_kwargs":"config の json.dumps の引数","generation":"真なら世代つきで保存する（既定は偽）"},
#  "戻り値":{"型":"なし"},"副作用":{"ファイル":"extra、model.pt、config.json の順に置き換える。config.json が最後なので、読み込み側が config を見つけた時は重みも新しい。世代つきでは model-<世代>.pt も作る"},
#  "補足":"世代つきの読込みは resolve_model_pair を使うと、rename の途中で kill されても config.json と同じ世代の重みだけを読める"}
def atomic_save_model_pair(out_dir, weights, config, extra=(), json_kwargs=None, generation=False):
    import torch
    kw = {"ensure_ascii": False, "indent": 2} if json_kwargs is None else json_kwargs
    items = [(os.path.join(out_dir, name), data) for name, data in extra]
    if not generation:
        items.append((os.path.join(out_dir, "model.pt"), lambda f: torch.save(weights, f)))
        items.append((os.path.join(out_dir, "config.json"), json.dumps(config, **kw).encode("utf-8")))
        atomic_write_group(items)
        return
    gen = f"{time.time_ns():x}-{os.getpid()}"
    gen_path = os.path.join(out_dir, f"model-{gen}.pt")
    atomic_write(gen_path, lambda f: torch.save(weights, f))  # 新しい名前なので、読み込み中の旧世代には触れない

    def copy_weights(f):
        # 世代つきの重みを、従来の名前（model.pt）の内容としても書く
        with open(gen_path, "rb") as src:
            shutil.copyfileobj(src, f)

    items.append((os.path.join(out_dir, "model.pt"), copy_weights))
    items.append((os.path.join(out_dir, "config.json"), json.dumps(dict(config, generation=gen), **kw).encode("utf-8")))
    atomic_write_group(items)
    for name in os.listdir(out_dir):  # 組の置き換えが済んだので、古い世代の重みを消す
        if name.startswith("model-") and name.endswith(".pt") and name != f"model-{gen}.pt":
            _remove(os.path.join(out_dir, name))


# {"責務":{"resolve_model_pair":"成果物のフォルダから、同じ世代の config.json の中身と重みのパスを返す（U517）"},
#  "処理":["config.json を読む","generation があり、その世代の model-<世代>.pt が有ればそれを返す","世代が無い（従来の成果物）か世代の重みが無ければ model.pt を返す"],
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{"cfg_weights":"(config の辞書, 重みのパス)"},
#  "副作用":"なし（読むだけ）","エラー":"config.json が読めない・JSON でない時は OSError・json.JSONDecodeError をそのまま送出する",
#  "補足":"config.json が新旧どちらでも、その config が指す世代の重みを返すため、新旧が混ざらない"}
def resolve_model_pair(model_dir):
    with open(os.path.join(model_dir, "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    gen = cfg.get("generation") if isinstance(cfg, dict) else None
    if isinstance(gen, str) and gen:
        path = os.path.join(model_dir, f"model-{gen}.pt")
        if os.path.exists(path):
            return cfg, path
    return cfg, os.path.join(model_dir, "model.pt")
