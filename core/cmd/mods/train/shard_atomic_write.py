# 層の連番シャードを一時ファイル経由で正式な名前に置き換える（U4903）。
# 設計書 docs/design/layer-shards.md の「4. 書き込み」（*.partial に書き、fsync してから名前を変える）に対応する。
# 外部接続・GPU は使わない。ファイルは対象と同じフォルダにだけ作る（試験は一時ディレクトリで行う）。
# {"責務":{"module":"シャードを *.partial に書き、fsync してから正式な名前へ置き換える。失敗時は一時ファイルを消す"},
#  "処理":["保存先の名前と内容を検査する","同じフォルダの *.partial に書き、flush して fsync する","os.replace で正式な名前へ置き換える","失敗時は *.partial を消して例外を再送出する"],
#  "補足":["設計書に無い値は次のとおり仮に決める",
#         "一時名は 正式な名前 + .partial とする（設計書の *.partial に合わせる）",
#         "置き換えの後、フォルダの同期（fsync）を試みる。対応していない環境では無視する",
#         "内容は bytes か、書き込み先を受け取る関数のどちらでもよい"]}
import os

# 一時ファイルの接尾辞（設計書の *.partial）
PARTIAL_SUFFIX = ".partial"


# {"責務":{"_check_target":"保存先のパスが空でなく、一時ファイルの接尾辞で終わっていないことを確かめる"},
#  "引数":{"path":"保存先のパス"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"文字列でない、空、または .partial で終わる時"}}
def _check_target(path):
    if not isinstance(path, str) or path == "":
        raise ValueError("保存先のパスは空でない文字列にしてください")
    # 正式な名前が .partial で終わると、一時ファイルと区別できなくなるので拒否する
    if path.endswith(PARTIAL_SUFFIX):
        raise ValueError("保存先の名前は .partial で終わらないようにしてください")


# {"責務":{"_fsync_dir":"フォルダの更新を fsync で確実にディスクへ書く（対応していない環境では何もしない）"},
#  "引数":{"folder":"同期するフォルダのパス"},
#  "戻り値":{"型":"なし"},
#  "副作用":{"ファイル":"フォルダのメタデータを書き出す"}}
def _fsync_dir(folder):
    # Windows などフォルダを開けない環境では、名前の置き換えだけで完了とする
    try:
        fd = os.open(folder, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


# {"責務":{"atomic_write_shard":"シャードの内容を *.partial に書き、fsync してから path へ置き換える"},
#  "処理":["保存先の名前を検査する","同じフォルダに path + .partial を作って内容を書く","flush と fsync をする","os.replace で path へ置き換え、フォルダを同期する","失敗時は .partial を消して例外を再送出する"],
#  "引数":{"path":"正式な保存先のパス","content":"bytes、または一時ファイル（バイナリ）を受け取る関数"},
#  "戻り値":{"型":"なし"},
#  "副作用":{"ファイル":"成功時は path を作る（既存は置き換える）。失敗時は path を変えず、.partial も残さない"},
#  "エラー":{"ValueError":"保存先の名前が不正、または content が bytes でも関数でもない時","OSError":"書き込みや置き換えの失敗は、そのまま送出する"}}
def atomic_write_shard(path, content):
    _check_target(path)
    if not isinstance(content, (bytes, bytearray)) and not callable(content):
        raise ValueError("内容は bytes か、書き込み先を受け取る関数にしてください")

    tmp = path + PARTIAL_SUFFIX
    folder = os.path.dirname(os.path.abspath(path))
    try:
        # 一時名に書いてから fsync し、途中で止まっても正式な名前には何も現れないようにする
        with open(tmp, "wb") as f:
            if isinstance(content, (bytes, bytearray)):
                f.write(content)
            else:
                content(f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        # 失敗時は一時ファイルを消し、例外はそのまま送出する
        try:
            os.remove(tmp)
        except FileNotFoundError:
            pass
        raise
    _fsync_dir(folder)
