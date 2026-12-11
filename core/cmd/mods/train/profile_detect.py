# 機器から判定する類型 J（他の利用者のセッション）・K（電池と電源）・O（取り外せるデバイス）の検知（U465）。
# 読めない時は重ねない（False）。読み取りは関数の引数で差し替えられ、試験は偽の値で行う。hardware.py は変えない。
# {"責務":{"module":"Linux の utmp・sysfs・マウント表を読み、J・K・O に当てはまるかを返す。読めない時は False（安全側の既定）"},
#  "処理":["detect_other_sessions: utmp の利用者名から、自分以外の利用者のセッションがあるかを見る（J）","detect_on_battery: 電池があり、電源につながっていないかを見る（K）","detect_removable: 指定のパスのデバイスが取り外せる（removable が 1、または USB）かを見る（O）"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"読むだけ。読み取りの関数を引数で差し替えられる"}}
import os
import pwd
import re
import sys

UTMP_PATH = "/run/utmp"
UTMP_RECORD = 384  # glibc（x86_64）の struct utmp の大きさ
UTMP_USER_PROCESS = 7  # ut_type の USER_PROCESS（ログインのセッション）
UTMP_USER_OFFSET = 44  # ut_user の位置（ut_type・ut_pid・ut_line・ut_id の後）
UTMP_USER_SIZE = 32
POWER_ROOT = "/sys/class/power_supply"
MOUNTS_PATH = "/proc/mounts"


# {"責務":{"_read_bytes":"ファイルの中身をバイト列で読む。読めない時は None"},
#  "引数":{"path":"ファイルのパス"},"戻り値":{"data":"バイト列（読めない時 None）"},"副作用":{"ファイル":"読むだけ"}}
def _read_bytes(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError:
        return None


# {"責務":{"_read_text":"ファイルの中身を文字列で読み、前後の空白を除く。読めない時は None"},
#  "引数":{"path":"ファイルのパス"},"戻り値":{"text":"文字列（読めない時 None）"},"副作用":{"ファイル":"読むだけ"}}
def _read_text(path):
    data = _read_bytes(path)
    return None if data is None else data.decode("utf-8", "replace").strip()


# {"責務":{"_current_user":"今の利用者の名前を返す。取れない時は None"},
#  "戻り値":{"name":"利用者の名前（取れない時 None）"}}
def _current_user():
    try:
        return pwd.getpwuid(os.getuid()).pw_name
    except (KeyError, OSError):
        return None


# {"責務":{"detect_other_sessions":"utmp のログイン記録から、自分以外の利用者のセッションが 1 つ以上あるかを返す（類型 J）"},
#  "処理":["utmp を読む。読めない・空の時は False","記録を 384 バイトずつ区切り、ログインのセッション（USER_PROCESS）の利用者名を見る","自分の名前と違う利用者が一人でもいれば True","自分の名前が取れない時は False（他の利用者かどうか判定できないため）"],
#  "引数":{"read":"バイト列を返す関数（省略時は実機の utmp）","current_user":"自分の名前（省略時は実行者）","path":"utmp のパス"},
#  "戻り値":{"result":"他の利用者のセッションがあれば True、無い・取れない時は False"},
#  "副作用":{"ファイル":"utmp を読むだけ"},
#  "補足":["記録の配置は glibc（x86_64）の想定。配置が違う環境では読めない扱いになりうる（未確定）"]}
def detect_other_sessions(read=None, current_user=None, path=UTMP_PATH):
    read = read or _read_bytes
    me = current_user if current_user is not None else _current_user()
    if not me:
        return False
    data = read(path)
    if not data:
        return False
    for off in range(0, len(data) - UTMP_RECORD + 1, UTMP_RECORD):
        ut_type = int.from_bytes(data[off:off + 2], sys.byteorder, signed=True)
        if ut_type != UTMP_USER_PROCESS:
            continue
        raw = data[off + UTMP_USER_OFFSET:off + UTMP_USER_OFFSET + UTMP_USER_SIZE]
        user = raw.split(b"\0", 1)[0].decode("utf-8", "replace")
        if user and user != me:
            return True
    return False


# {"責務":{"_on_battery_state":"電源の一覧から、電池の有無と電源の接続（接続・切断・読めない）を集める"},
#  "処理":["電源の名前の一覧を読む。読めなければ None","種類が Battery の機器を電池として数える","種類が Mains・USB などの電源の online を読む（1 は接続、0 は切断、読めない時は None）"],
#  "引数":{"read":"パスから文字列を返す関数","listdir":"フォルダの名前の一覧を返す関数（読めない時 None）","root":"電源の一覧のフォルダ"},
#  "戻り値":{"result":"(電池の数, 電源の online の一覧) の組。一覧が読めない時は None"}}
def _on_battery_state(read, listdir, root):
    names = listdir(root)
    if names is None:
        return None
    batteries, mains = 0, []
    for name in sorted(names):
        kind = read(f"{root}/{name}/type")
        if kind == "Battery":
            batteries += 1
        elif kind and (kind.startswith("Mains") or kind.startswith("USB")):
            mains.append(read(f"{root}/{name}/online"))
    return batteries, mains


# {"責務":{"detect_on_battery":"電池がある機器で、電源につながっていないかを返す（類型 K）"},
#  "処理":["電源の一覧が読めない時、電池が無い時は False（重ねない）","電源の online が一つでも 1 なら、電源につながっているので False","電源の online が 0 なら、電池で動いているので True","電池は分かるが電源の状態が読めない時は、電池で動くとみなして True（安全側）"],
#  "引数":{"read":"パスから文字列（無ければ None）を返す関数（省略時は実機）","listdir":"フォルダの名前の一覧を返す関数（省略時は実機）","root":"電源の一覧のフォルダ"},
#  "戻り値":{"result":"電池で動いていれば True。判定できない時は False"},
#  "副作用":{"ファイル":"sysfs の電源の情報を読むだけ"},
#  "補足":["電池の残りの閾値（初期値 20%）は、この判定ではなく K の動作の設定で扱う（未確定）"]}
def detect_on_battery(read=None, listdir=None, root=POWER_ROOT):
    read = read or _read_text
    listdir = listdir or _listdir
    state = _on_battery_state(read, listdir, root)
    if state is None:
        return False
    batteries, mains = state
    if batteries == 0:
        return False
    if any(v == "1" for v in mains):
        return False
    if any(v == "0" for v in mains):
        return True
    return True  # 電池は分かるが電源の状態が読めない：電池で動くとみなす（安全側）


# {"責務":{"_listdir":"フォルダの中の名前の一覧を返す。読めない時は None"},"引数":{"path":"フォルダ"},"戻り値":{"names":"名前の一覧（読めない時 None）"}}
def _listdir(path):
    try:
        return os.listdir(path)
    except OSError:
        return None


# {"責務":{"_disk_name":"パーティションの名前から、ディスクの名前を返す（sdb1 → sdb、nvme0n1p2 → nvme0n1）"},
#  "引数":{"name":"デバイスの名前（/dev/ の後ろ）"},"戻り値":{"disk":"ディスクの名前"}}
def _disk_name(name):
    m = re.match(r"^((?:nvme\d+n\d+|mmcblk\d+))p\d+$", name)
    if m:
        return m.group(1)
    return re.sub(r"\d+$", "", name)


# {"責務":{"_device_of":"マウント表（/proc/mounts の形）から、パスを含む最も深い場所のデバイス名を返す"},
#  "処理":["各行の 1 列目（デバイス）と 2 列目（場所）を読む。場所の空白の表記 \\040 を戻す","場所がパスの先頭と一致する（区切りを含む）もののうち、一番長いものを選ぶ","デバイスが /dev/ で始まるものだけ、名前を返す"],
#  "引数":{"mounts":"マウント表の文字列","path":"判定するパス（実在の絶対パス）"},
#  "戻り値":{"name":"/dev/ の後ろの名前（見つからない時 None）"}}
def _device_of(mounts, path):
    best, best_len = None, -1
    for line in mounts.splitlines():
        fields = line.split()
        if len(fields) < 2:
            continue
        source, where = fields[0], fields[1].replace("\\040", " ").replace("\\011", "\t")
        if not (path == where or path.startswith(where.rstrip("/") + "/")):
            continue
        if len(where) > best_len and source.startswith("/dev/"):
            best, best_len = source[len("/dev/"):], len(where)
    return best


# {"責務":{"detect_removable":"指定のパスのあるデバイスが取り外せるか（removable が 1、または USB 接続）を返す（類型 O）"},
#  "処理":["パスの実在の場所を求める","マウント表からデバイスを探す。無ければ False","デバイスのディスクの名前を求め、/sys/block/<名前>/removable が 1 なら True","そのディスクの sysfs の実体のパスに usb を含むなら True","どれも取れない時は False"],
#  "引数":{"path":"退避先や保存先のパス","mounts":"マウント表の文字列（省略時は /proc/mounts）","read":"パスから文字列（無ければ None）を返す関数","realpath":"実体のパスを返す関数（省略時は os.path.realpath）"},
#  "戻り値":{"result":"取り外せるデバイスなら True。取れない時は False"},
#  "副作用":{"ファイル":"/proc/mounts と sysfs を読むだけ"},
#  "補足":["外付けでも removable が 0 のものは、USB のパスの判定で拾う。両方取れない時は False（利用者が選ぶ扱い）"]}
def detect_removable(path, mounts=None, read=None, realpath=None):
    read = read or _read_text
    realpath = realpath or os.path.realpath
    if mounts is None:
        mounts = _read_text(MOUNTS_PATH)
    if not mounts or not path:
        return False
    name = _device_of(mounts, realpath(path))
    if not name:
        return False
    disk = _disk_name(name)
    if read(f"/sys/block/{disk}/removable") == "1":
        return True
    resolved = realpath(f"/sys/block/{disk}")
    return bool(resolved) and "/usb" in resolved
