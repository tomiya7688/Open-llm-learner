package cli

import (
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"joinWarnings":"試験用に、注意の一覧を1つの文字列にする（照合しやすくするため）"},
//
//	"引数":{"ws":"注意の一覧"},"戻り値":{"text":"改行でつないだ文字列"}}
func joinWarnings(ws []string) string {
	return strings.Join(ws, "\n")
}

// {"責務":{"TestModWarningsOnlyWhenRecordedAndDifferent":"MODの注意は、両方に記録があって違う時だけ出すことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestModWarningsOnlyWhenRecordedAndDifferent(t *testing.T) {
	a := bench.Report{Mod: "official.llm"}
	if len(ModWarnings(a, bench.Report{Mod: "official.llm"})) != 0 {
		t.Fatal("同じMODで注意を出しています")
	}
	if len(ModWarnings(a, bench.Report{})) != 0 {
		t.Fatal("記録の無い結果で注意を出しています")
	}
	if w := joinWarnings(ModWarnings(a, bench.Report{Mod: "user.llm"})); !strings.Contains(w, "答えたMOD") {
		t.Fatalf("違うMODの注意がありません: %q", w)
	}
	if w := joinWarnings(ModWarnings(bench.Report{JudgeMod: "x"}, bench.Report{JudgeMod: "y"})); !strings.Contains(w, "判定のMOD") {
		t.Fatalf("判定MODの注意がありません: %q", w)
	}
}

// {"責務":{"TestModWarningsDigestAndIDRules":"同じ id の digest の違いを注意として出し、別の id の時は中身の注意を出さず、一方だけの記録では出さないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestModWarningsDigestAndIDRules(t *testing.T) {
	a := bench.Report{Mod: "official.llm", ModDigest: "sha-1"}
	if len(ModWarnings(a, bench.Report{Mod: "official.llm", ModDigest: "sha-1"})) != 0 {
		t.Fatal("同じ digest で注意を出しています")
	}
	if len(ModWarnings(a, bench.Report{Mod: "official.llm"})) != 0 {
		t.Fatal("digest の記録が一方だけの結果で注意を出しています")
	}
	if w := joinWarnings(ModWarnings(a, bench.Report{Mod: "official.llm", ModDigest: "sha-2"})); !strings.Contains(w, "答えたMODの中身") {
		t.Fatalf("digest の違いの注意がありません: %q", w)
	}
	// 判定の id が違えば、判定の digest が違っても、id の注意が先に出る
	// 別の MOD 同士は、id の注意だけを出す（中身の注意は出さない）
	ws := ModWarnings(bench.Report{JudgeMod: "a", JudgeDigest: "x"}, bench.Report{JudgeMod: "b", JudgeDigest: "y"})
	if len(ws) != 1 || !strings.Contains(ws[0], "判定のMODが違います") {
		t.Fatalf("別の MOD で中身の注意を出しています: %v", ws)
	}
	if w := joinWarnings(ModWarnings(bench.Report{Mod: "a", ModDigest: "x"}, bench.Report{Mod: "b", ModDigest: "y"})); strings.Contains(w, "中身") {
		t.Fatalf("別の MOD 同士で、中身（digest）の注意が出ています: %q", w)
	}
	if w := joinWarnings(ModWarnings(bench.Report{JudgeMod: "a", JudgeDigest: "x"}, bench.Report{JudgeMod: "a", JudgeDigest: "y"})); !strings.Contains(w, "判定のMODの中身") {
		t.Fatalf("判定の digest の注意がありません: %q", w)
	}
}

// {"責務":{"TestModWarningsReturnsAllLines":"答えたMODと判定のMODが両方変わった時、両方の注意を返すことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestModWarningsReturnsAllLines(t *testing.T) {
	ws := ModWarnings(
		bench.Report{Mod: "a", ModDigest: "1", JudgeMod: "j", JudgeDigest: "x"},
		bench.Report{Mod: "a", ModDigest: "2", JudgeMod: "j", JudgeDigest: "y"},
	)
	if len(ws) != 2 {
		t.Fatalf("両方の注意を返していません: %v", ws)
	}
}

// {"責務":{"TestCheckResumeMods":"途中結果と今の MOD が一致する時だけ再開を許し、id・digest・記録の食い違いで止めることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestCheckResumeMods(t *testing.T) {
	ok := bench.Report{Mod: "m", ModDigest: "d", JudgeMod: "j", JudgeDigest: "jd"}
	if err := checkResumeMods(ok, resumeMods{Mod: "m", Digest: "d", JudgeMod: "j", JudgeDigest: "jd", UsesJudge: true}); err != nil {
		t.Fatalf("一致しているのに止めています: %v", err)
	}
	if err := checkResumeMods(ok, resumeMods{Mod: "other", Digest: "d", JudgeMod: "j", JudgeDigest: "jd", UsesJudge: true}); err == nil {
		t.Fatal("MOD の id の違いを止めていません")
	}
	if err := checkResumeMods(ok, resumeMods{Mod: "m", Digest: "changed", JudgeMod: "j", JudgeDigest: "jd", UsesJudge: true}); err == nil {
		t.Fatal("MOD の digest の違いを止めていません")
	}
	if err := checkResumeMods(ok, resumeMods{Mod: "m", Digest: "", JudgeMod: "j", JudgeDigest: "jd", UsesJudge: true}); err == nil {
		t.Fatal("project.json から digest が消えたのに止めていません")
	}
	if err := checkResumeMods(ok, resumeMods{Mod: "m", Digest: "d", JudgeMod: "j", JudgeDigest: "changed", UsesJudge: true}); err == nil {
		t.Fatal("判定の digest の違いを止めていません")
	}
	// 記録の無い途中結果（digest 導入前）は、今 digest があれば止める
	old := bench.Report{Mod: "m"}
	if err := checkResumeMods(old, resumeMods{Mod: "m", Digest: "d", JudgeMod: "", JudgeDigest: "", UsesJudge: false}); err == nil {
		t.Fatal("digest の無い途中結果を、今の digest があるのに通しています")
	}
	// 判定を使わない定義では、判定の記録を見ない
	// 判定の MOD の id が違えば、判定の digest が同じでも止める
	if err := checkResumeMods(ok, resumeMods{Mod: "m", Digest: "d", JudgeMod: "other", JudgeDigest: "jd", UsesJudge: true}); err == nil {
		t.Fatal("判定の MOD の id の違いを止めていません")
	}
	if err := checkResumeMods(ok, resumeMods{Mod: "m", Digest: "d", JudgeMod: "other", JudgeDigest: "other", UsesJudge: false}); err != nil {
		t.Fatalf("判定を使わない定義で判定を見ています: %v", err)
	}
}

// {"責務":{"TestDigestMismatchReasons":"digest の不一致の理由が、記録の無い・要約が消えている・中身（要約）が違う で区別されることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestDigestMismatchReasons(t *testing.T) {
	if digestMismatch("x", "x") != nil {
		t.Fatal("同じ digest を不一致としています")
	}
	if err := digestMismatch("", "x"); err == nil || !strings.Contains(err.Error(), "記録の無い") {
		t.Fatalf("記録が無い理由になっていません: %v", err)
	}
	if err := digestMismatch("x", ""); err == nil || !strings.Contains(err.Error(), "要約が消えている") {
		t.Fatalf("消えた理由になっていません: %v", err)
	}
	if err := digestMismatch("x", "y"); err == nil || !strings.Contains(err.Error(), "中身（要約）が違う") {
		t.Fatalf("中身の違いの理由になっていません: %v", err)
	}
}
