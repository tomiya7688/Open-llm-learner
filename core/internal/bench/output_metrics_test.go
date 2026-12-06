package bench

import "testing"

// {"責務":{"TestAverageOutputCharsCountsRunesOfNonEmptyAnswers":"答えの平均の長さが、文字数で数えられ、空の答えを除くことを確かめる"},
//
//	"処理":["日本語と英字の答えと空の答えを入れた結果を作る","平均が文字数で、空を除いて出ることを見る"]}
func TestAverageOutputCharsCountsRunesOfNonEmptyAnswers(t *testing.T) {
	r := Report{Cases: []CaseResult{
		{ID: "a", Output: "あい"},  // 2 文字
		{ID: "b", Output: "abc"}, // 3 文字
		{ID: "c", Output: ""},    // 数えない
	}}
	if got := r.AverageOutputChars(); got != 2 { // (2+3)/2 = 2
		t.Fatalf("平均の長さ = %d, want 2", got)
	}
}

// {"責務":{"TestAverageOutputCharsWithoutAnswers":"答えが無い結果では平均が0になることを確かめる"}}
func TestAverageOutputCharsWithoutAnswers(t *testing.T) {
	if got := (Report{Cases: []CaseResult{{ID: "a"}}}).AverageOutputChars(); got != 0 {
		t.Fatalf("答えが無い時の平均 = %d, want 0", got)
	}
}
