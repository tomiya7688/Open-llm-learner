package bench

import (
	"fmt"
	"strings"
)

// 判定の答えの先頭に付く行の印。モデルはこの行に「合格」か「不合格」を書く。
const judgePrefix = "判定:"

// {"責務":{"JudgePrompt":"判定用のモデルに渡す依頼文を作る（問題・答え・基準を並べ、判定の書式を指定する）"},
//
//	"処理":["問題・答え・基準の順に並べる","1行目に「判定: 合格」か「判定: 不合格」だけを書くよう指定する"],
//	"引数":{"question":"問題文（会話を並べたもの）","answer":"採点される答え","criterion":"採点の基準（日本語の文）"},
//	"戻り値":{"prompt":"判定用モデルへの依頼文"}}
func JudgePrompt(question, answer, criterion string) string {
	return strings.Join([]string{
		"次の答えが、採点の基準を満たすかを判定してください。",
		"",
		"問題:",
		question,
		"",
		"答え:",
		answer,
		"",
		"採点の基準:",
		criterion,
		"",
		"出力は1行目だけにしてください。基準を満たすなら「判定: 合格」、満たさないなら「判定: 不合格」と書いてください。",
	}, "\n")
}

// {"責務":{"ParseJudgeVerdict":"判定用モデルの出力から、合格か不合格かを読み取る"},
//
//	"処理":["行を上から見て、判定の印（判定:）のある最初の行を探す","印の後ろが「合格」なら合格、「不合格」なら不合格とする","印が無い・読めない時は、判定できないとする"],
//	"引数":{"text":"判定用モデルの出力"},
//	"戻り値":{"passed":"合格か","ok":"判定を読めたか","reason":"判定の理由（短い説明）"}}
func ParseJudgeVerdict(text string) (passed bool, ok bool, reason string) {
	for _, line := range strings.Split(text, "\n") {
		line = strings.TrimSpace(line)
		if !strings.HasPrefix(line, judgePrefix) {
			continue
		}
		// 印の後ろは、空白と句点を除いて「合格」か「不合格」と完全に一致する時だけ判定とする（「合格とは言えません」は判定しない）
		verdict := strings.Trim(strings.TrimPrefix(line, judgePrefix), " \t。.")
		switch verdict {
		case "不合格":
			return false, true, "判定用のモデルは不合格と判定しました"
		case "合格":
			return true, true, "判定用のモデルは合格と判定しました"
		}
		// 判定の印が付いた最初の行で決める（後の行に別の判定が書かれていても見ない）
		break
	}
	return false, false, "判定用のモデルの出力を読めませんでした"
}

// {"責務":{"questionText":"問題の会話を、判定の依頼文に載せる形（役割: 内容 の行）にする"},
//
//	"引数":{"msgs":"問題の会話"},"戻り値":{"text":"会話の文字列"}}
func questionText(msgs []Message) string {
	lines := make([]string, 0, len(msgs))
	for _, m := range msgs {
		lines = append(lines, fmt.Sprintf("%s: %s", m.Role, m.Content))
	}
	return strings.Join(lines, "\n")
}
