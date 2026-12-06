package cli

import (
	"fmt"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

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

// {"責務":{"ModWarnings":"2つの結果で答えたMOD（または判定のMOD）が違う時、比べ方に注意する行を全て返す"},
//
//	"処理":["答えたMOD（id）の違いを見る","判定のMOD（id）の違いを見る","id が同じ時だけ、答えたMODと判定のMODの中身（digest）の違いを見る（両方に digest の記録がある時だけ比べる。片方だけなら比べない）"],
//	"引数":{"a":"1つ目の結果","b":"2つ目の結果"},"戻り値":{"lines":"注意の文の一覧（無ければ空）"}}
func ModWarnings(a, b bench.Report) []string {
	var lines []string
	if a.Mod != "" && b.Mod != "" && a.Mod != b.Mod {
		lines = append(lines, "注意: 答えたMODが違います（"+a.Mod+" と "+b.Mod+"）")
	}
	if a.JudgeMod != "" && b.JudgeMod != "" && a.JudgeMod != b.JudgeMod {
		lines = append(lines, "注意: 判定のMODが違います（"+a.JudgeMod+" と "+b.JudgeMod+"）")
	}
	// 中身の違いは、id が同じ時だけ言う（別の MOD 同士の違いは、上の id の注意で足りる）
	if a.Mod == b.Mod && a.ModDigest != "" && b.ModDigest != "" && a.ModDigest != b.ModDigest {
		lines = append(lines, "注意: 答えたMODの中身（digest）が違います（id は同じ）")
	}
	if a.JudgeMod == b.JudgeMod && a.JudgeDigest != "" && b.JudgeDigest != "" && a.JudgeDigest != b.JudgeDigest {
		lines = append(lines, "注意: 判定のMODの中身（digest）が違います（id は同じ）")
	}
	if a.ArtifactDigest != "" && b.ArtifactDigest != "" && a.ArtifactDigest != b.ArtifactDigest {
		lines = append(lines, "注意: 成果物（基底モデル）が違います（"+a.Artifact+" と "+b.Artifact+"）")
	}
	return lines
}

// {"責務":{"resumeMods":"再開の確認に使う、今の MOD と判定の MOD（id と digest）をまとめる"},
//
//	"フィールド":{"Mod":"今の MOD の id","Digest":"今の MOD の要約","JudgeMod":"今の判定の MOD の id","JudgeDigest":"今の判定の MOD の要約","UsesJudge":"判定を使うか",
//	  "Artifact・ArtifactDigest":"今の成果物の id と要約（プリセットの sha256）。プリセットを使わない時は空"}}
type resumeMods struct {
	Mod            string
	Digest         string
	JudgeMod       string
	JudgeDigest    string
	UsesJudge      bool
	ArtifactDigest string
	Artifact       string
}

// {"責務":{"checkResumeMods":"途中結果と今の MOD（id と digest）が一致するかを確かめ、違えば再開を止める"},
//
//	"処理":["答えたMOD の id が記録と違えば止める","答えたMOD の digest が記録と違えば止める（記録が無い途中結果は、今 digest があれば止める）","成果物（プリセットの sha256）が記録と違えば止める","判定を使う定義では、判定のMOD の id と digest を同じように確かめる"],
//	"引数":{"r":"途中結果","want":"今の MOD・判定の MOD・成果物（resumeMods。判定の値は UsesJudge が真の時だけ見る）"},
//	"エラー":{"error":"id または digest が違う、または記録が無い時"}}
func checkResumeMods(r bench.Report, want resumeMods) error {
	bindMod, modDigest, judgeMod, judgeDigest, usesJudge := want.Mod, want.Digest, want.JudgeMod, want.JudgeDigest, want.UsesJudge
	// 成果物（基底モデル）が違えば、別のモデルの答えが混ざるので止める（どちらも無い時は一致）
	if r.Artifact != want.Artifact || r.ArtifactDigest != want.ArtifactDigest {
		switch {
		case r.ArtifactDigest == "" && want.ArtifactDigest != "":
			return fmt.Errorf("途中結果には成果物（基底モデル）の記録が無いので再開しません（今は成果物を指定しています）")
		case r.ArtifactDigest != "" && want.ArtifactDigest == "":
			return fmt.Errorf("途中結果は成果物（基底モデル）を使って作られたので、成果物を指定して再開してください")
		case r.Artifact != want.Artifact:
			return fmt.Errorf("途中結果の成果物（%s）と今の成果物（%s）が違うので再開しません", r.Artifact, want.Artifact)
		default:
			return fmt.Errorf("途中結果の成果物（基底モデル）の要約が、今の成果物と違うので再開しません")
		}
	}
	if r.Mod != "" && r.Mod != bindMod {
		return fmt.Errorf("途中結果は MOD %s の答えです。今の MOD %s と違うので再開しません", r.Mod, bindMod)
	}
	if err := digestMismatch(r.ModDigest, modDigest); err != nil {
		return fmt.Errorf("途中結果の MOD %s は再開しません（理由: %w）", bindMod, err)
	}
	if !usesJudge {
		return nil
	}
	if r.JudgeMod != "" && r.JudgeMod != judgeMod {
		return fmt.Errorf("途中結果は判定の MOD %s です。今の判定の MOD %s と違うので再開しません", r.JudgeMod, judgeMod)
	}
	if err := digestMismatch(r.JudgeDigest, judgeDigest); err != nil {
		return fmt.Errorf("途中結果の判定の MOD %s は再開しません（理由: %w）", judgeMod, err)
	}
	return nil
}

// {"責務":{"digestMismatch":"記録の digest と今の digest が一致するかを確かめ、違えば理由を返す（記録が無い・今は無い・中身が違う を区別する）"},
//
//	"処理":["両方とも空なら一致とする","記録だけが空なら、記録の無い途中結果だと答える","今だけが空なら、project.json から消えたと答える","両方あって違えば、中身が違うと答える"],
//	"引数":{"recorded":"途中結果に記録された digest","now":"今の digest"},"戻り値":{"err":"一致しない時の理由（一致すれば nil）"}}
func digestMismatch(recorded, now string) error {
	switch {
	case recorded == now:
		return nil
	case recorded == "":
		return fmt.Errorf("記録の無い途中結果（要約が無かった時の結果）で、今は要約がある")
	case now == "":
		return fmt.Errorf("project.json から要約が消えている（MOD の項目ごと、または digest が消えた）")
	default:
		return fmt.Errorf("中身（要約）が違う")
	}
}

// {"責務":{"modRefOf":"Projectに記録されたMODの版と要約を、id で探す（無ければ空）"},
//
//	"処理":["Mods を id で探す","見つかればその記録を返す"],
//	"引数":{"p":"Project","id":"MODのid"},"戻り値":{"ref":"MODの記録（無ければ空）"}}
func modRefOf(p *project.Project, id string) project.ModRef {
	for _, m := range p.Mods {
		if m.ID == id {
			return m
		}
	}
	return project.ModRef{}
}
