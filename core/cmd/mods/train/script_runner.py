"""Luau・Ruby の実行器の境界を定めるモジュールです。

標準ライブラリのみを使います。このモジュールはどの処理も起動しません。
既定の実行器は実行系の有無を確かめず、「未検出」を返すだけです。
実機で実行する実装は、run(source, args) を持つ別のオブジェクトを登録して差し替えます。
"""

# 実行器の名前から（実行系のコマンド名, 拡張子）への固定の対応です。
# 補足: 対応を増やす時はこの辞書だけを変えます。
RUNNERS = {"luau": ("luau", ".luau"), "ruby": ("ruby", ".rb")}

# 原文の長さの上限（文字数）です。
MAX_SOURCE_LENGTH = 100000


# {"責務":"実行器の名前と実行器オブジェクトの対応を保持する","処理":["名前と実行器の型を検査する","名前ごとに実行器を登録する","名前から実行器を取り出す"],"引数":{"なし":"生成時の引数はない"},"戻り値":"RunnerRegistry のインスタンス","エラー":"登録や取り出しで型が誤っている時は ValueError"}
class RunnerRegistry:
    # 名前から実行器への対応を、辞書として内部に持ちます。
    def __init__(self):
        self._runners = {}

    # {"責務":"実行器を名前で登録する","処理":["名前が文字列かを確かめる","実行器に run メソッドがあるかを確かめる","辞書に登録する"],"引数":{"name":"実行器の名前（文字列）","runner":"run(source, args) を持つオブジェクト"},"戻り値":"None","副作用":"内部の辞書に登録する。同じ名前は上書きする","エラー":"名前が文字列でない時や run が無い時は ValueError"}
    def register(self, name, runner):
        # 名前は文字列でなければ登録できません。
        if not isinstance(name, str):
            raise ValueError("実行器の名前は文字列で指定してください。")
        # run を持たないものは実行器として使えません。
        if not callable(getattr(runner, "run", None)):
            raise ValueError("実行器には run メソッドが必要です。")
        self._runners[name] = runner

    # {"責務":"名前に対応する実行器を取り出す","処理":["名前が文字列かを確かめる","辞書から探す"],"引数":{"name":"実行器の名前（文字列）"},"戻り値":"実行器。無い時は None","副作用":"なし","エラー":"名前が文字列でない時は ValueError"}
    def get(self, name):
        # 名前が文字列でない時は型の誤りとして扱います。
        if not isinstance(name, str):
            raise ValueError("実行器の名前は文字列で指定してください。")
        return self._runners.get(name)


# {"責務":"実行系が見つからない時に使う既定の実行器","処理":["コマンド名を保持する","run の呼び出しを受けても実行せず、未検出の結果を返す"],"引数":{"command":"実行系のコマンド名（文字列）"},"戻り値":"NotDetectedRunner のインスタンス","副作用":"なし。外部の実行系は起動しない","エラー":"なし"}
class NotDetectedRunner:
    # 実行系のコマンド名を内部に保持します。
    def __init__(self, command):
        self.command = command

    # {"責務":"実行せずに未検出の結果を返す","処理":["コマンド名を入れた理由の文を作る","ok False の辞書にして返す"],"引数":{"source":"実行しない原文（使わない）","args":"引数の列（使わない）"},"戻り値":"ok が False で reason を持つ辞書","副作用":"なし。プロセスは起動しない","エラー":"なし"}
    def run(self, source, args):
        # 実行は行わず、利用者に見えるように未検出の理由だけを返します。
        return {"ok": False, "reason": f"未検出: {self.command} が見つかりません"}


# {"責務":"既定の実行器を全ての既知の名前で登録した対応表を作る","処理":["RUNNERS の名前ごとに NotDetectedRunner を作る","RunnerRegistry に登録する"],"引数":{"なし":"引数はない"},"戻り値":"既定の実行器を持つ RunnerRegistry","副作用":"なし","エラー":"なし"}
def make_default_registry():
    # 既知の名前ごとに未検出の実行器を置きます。
    registry = RunnerRegistry()
    for name, (command, _suffix) in RUNNERS.items():
        registry.register(name, NotDetectedRunner(command))
    return registry


# {"責務":"原文が実行器に渡せるかを、名前と長さと空かどうかで検査する","処理":["名前と原文の型を確かめる","名前が既知かを RUNNERS で確かめる","原文が空でないかを確かめる","原文の長さが上限以内かを確かめる","問題の一覧から ok を決める"],"引数":{"name":"実行器の名前（文字列）","source":"検査する原文（文字列）"},"戻り値":"ok（真偽値）と problems（問題の文の列）を持つ辞書","副作用":"なし","エラー":"名前や原文が文字列でない時は ValueError"}
def check_source(name, source):
    # 型の誤りは問題の一覧ではなく、呼び出し側の誤りとして例外にします。
    if not isinstance(name, str):
        raise ValueError("実行器の名前は文字列で指定してください。")
    if not isinstance(source, str):
        raise ValueError("原文は文字列で指定してください。")

    problems = []
    # 未知の名前は拡張子の決まりがないので、問題として返します。
    if name not in RUNNERS:
        problems.append(f"未知の実行器です: {name}")
    # 空の原文は実行しても意味がないので問題にします。
    if source.strip() == "":
        problems.append("原文が空です。")
    # 長すぎる原文は上限を超えるので問題にします。
    if len(source) > MAX_SOURCE_LENGTH:
        problems.append(f"原文が長すぎます（上限 {MAX_SOURCE_LENGTH} 文字）。")

    return {"ok": not problems, "problems": problems}
