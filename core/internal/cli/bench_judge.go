package cli

import "github.com/tomiya7688/open-llm-learner/core/internal/bench"

// {"責務":{"hasJudgeCase":"定義に、判定用のモデルで採点する問題（judge）があるかを調べる"},
//
//	"引数":{"s":"問題集"},"戻り値":{"ok":"judge の問題が1つでもあれば true"}}
func hasJudgeCase(s bench.Suite) bool {
	for _, c := range s.Cases {
		if c.Expect.Type == bench.ExpectJudge {
			return true
		}
	}
	return false
}

// {"責務":{"judgeCapabilityFor":"定義に judge の問題があれば判定の能力名を、無ければ空を返す（判定の能力を呼ばせないため）"},
//
//	"引数":{"s":"問題集","capability":"判定の能力名"},"戻り値":{"name":"判定の能力名（judge の問題が無ければ空）"}}
func judgeCapabilityFor(s bench.Suite, capability string) string {
	if hasJudgeCase(s) {
		return capability
	}
	return ""
}

// {"責務":{"ModWarning":"2つの結果で答えたMOD（または判定のMOD）が違う時、比べ方に注意する一行を返す"},
//
//	"処理":["答えたMODが両方分かり、違えば注意を作る","判定のMODが両方分かり、違えば注意を作る","どちらも同じか、記録が無い時は空を返す"],
//	"引数":{"a":"1つ目の結果","b":"2つ目の結果"},"戻り値":{"text":"注意の文（無ければ空）"}}
func ModWarning(a, b bench.Report) string {
	if a.Mod != "" && b.Mod != "" && a.Mod != b.Mod {
		return "注意: 答えたMODが違います（" + a.Mod + " と " + b.Mod + "）"
	}
	if a.JudgeMod != "" && b.JudgeMod != "" && a.JudgeMod != b.JudgeMod {
		return "注意: 判定のMODが違います（" + a.JudgeMod + " と " + b.JudgeMod + "）"
	}
	return ""
}
