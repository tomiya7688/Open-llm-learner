# 保護者の同意の記録と、範囲ごとの許可の判定（U2008）。標準ライブラリだけを使う。
# {"責務":{"module":"保護者の同意を役割の語と範囲と日時の記録として作り、範囲ごとに許可されているかを判定する（個人情報は保存しない）"},
#  "処理":["guardian は役割の語だけを受け付け、氏名や連絡先らしい値は拒否する","scope は空でない文字列にする","at は ISO 8601（秒まで）の形式を検査する","判定は記録が空なら許可しない"],
#  "引数":{},"戻り値":{},"副作用":{},
#  "補足":{"既定":"範囲の既定は空で、記録が無い時は何も許可しない"}}
import datetime
import re

# 保護者の語の最大文字数（これを超える値は氏名や文章とみなして拒否する）
_GUARDIAN_MAX_LEN = 40

# 日時の形式（秒まで。例: 2026-12-14T09:30:00）
_AT_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")

# 氏名や連絡先と判断する文字（数字・@・空白・URL の区切り）
_PERSONAL_PATTERN = re.compile(r"[0-9@\s]|://")


# {"責務":{"_check_guardian":"保護者の語が役割の語として妥当かを検査する"},
#  "引数":{"guardian":"保護者の語（例: 保護者）"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"空、40文字超、数字・@・空白・URL を含む場合"}}
def _check_guardian(guardian):
    # 型が文字列でない、または前後の空白を除いた後に空の時は拒否する
    if not isinstance(guardian, str) or not guardian.strip():
        raise ValueError("guardian は空でない文字列にしてください")
    # 文字数を超える値は氏名や文章の可能性が高いので拒否する
    if len(guardian) > _GUARDIAN_MAX_LEN:
        raise ValueError("guardian は 40 文字以内の役割の語にしてください")
    # 数字・@・空白・URL の区切りは個人情報の可能性があるので拒否する
    if _PERSONAL_PATTERN.search(guardian.strip()):
        raise ValueError("guardian には役割の語だけを書き、氏名や連絡先は入れないでください")


# {"責務":{"_check_scope":"範囲の名前が空でない文字列であるかを検査する"},
#  "引数":{"scope":"許可する範囲の名前"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"文字列でない、または空の場合"}}
def _check_scope(scope):
    # 範囲は空でない文字列で表す（空の範囲は許可の対象にならない）
    if not isinstance(scope, str) or not scope.strip():
        raise ValueError("scope は空でない文字列にしてください")


# {"責務":{"_check_at":"日時が ISO 8601（秒まで）の形式で、実在する日時であるかを検査する"},
#  "引数":{"at":"日時の文字列（例: 2026-12-14T09:30:00）"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"形式が違う、または実在しない日時の場合"}}
def _check_at(at):
    # 形式が違う（文字列でない・桁やT の位置が違う）場合は拒否する
    if not isinstance(at, str) or not _AT_PATTERN.match(at):
        raise ValueError("at は ISO 8601（秒まで）の形式（例: 2026-12-14T09:30:00）にしてください")
    # 形式が合っても実在しない日時（13 月など）は strptime で拒否する
    try:
        datetime.datetime.strptime(at, "%Y-%m-%dT%H:%M:%S")
    except ValueError as e:
        raise ValueError("at は実在する日時にしてください") from e


# {"責務":{"record_consent":"保護者の同意を一件の記録（辞書）にする"},
#  "処理":["guardian・scope・at の形式を検査する","役割の語・範囲・日時の三つを持つ辞書を作る"],
#  "引数":{"guardian":"保護者の役割の語（例: 保護者）。氏名や連絡先は入れない","scope":"許可する範囲の名前","at":"同意の日時（ISO 8601・秒まで）"},
#  "戻り値":{"型":"dict","内容":{"guardian":"役割の語","scope":"範囲","at":"日時"}},
#  "副作用":{},
#  "エラー":{"ValueError":"guardian・scope・at のいずれかが形式に合わない場合"}}
def record_consent(guardian, scope, at):
    # 三つの値をそれぞれ検査し、問題があれば記録を作らずに例外にする
    _check_guardian(guardian)
    _check_scope(scope)
    _check_at(at)
    # 検査を通った値だけを記録にする（前後の空白は取り除く）
    return {"guardian": guardian.strip(), "scope": scope, "at": at}


# {"責務":{"is_allowed":"記録の中に、指定の範囲への同意があるかを判定する"},
#  "処理":["範囲の形式を検査する","記録が空なら許可しない","範囲が一致する記録が一つでもあれば許可する"],
#  "引数":{"records":"record_consent が作った記録の一覧","scope":"判定したい範囲の名前"},
#  "戻り値":{"型":"bool","内容":"範囲に同意があれば True、無ければ False"},
#  "副作用":{},
#  "エラー":{"ValueError":"scope が空の文字列などの場合"}}
def is_allowed(records, scope):
    # 範囲の形式を検査する（空の範囲は判定できない）
    _check_scope(scope)
    # 記録が無い時は許可しない（既定は空）
    if not records:
        return False
    # 範囲が一致する記録が一つでもあれば許可する（範囲違いの記録は無視する）
    for record in records:
        if isinstance(record, dict) and record.get("scope") == scope:
            return True
    return False
