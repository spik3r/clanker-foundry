package securityreport

import (
	"bytes"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/spik3r/clanker-foundry/modeling/diagram/contract"
)

func testModel(t *testing.T, name string) []byte {
	t.Helper()
	data, err := os.ReadFile(filepath.Join("..", "examples", "security-reports", name+".json"))
	if err != nil {
		t.Fatal(err)
	}
	return data
}

func TestBothReportsGenerateAndCheck(t *testing.T) {
	generator := contract.Generator{ID: "diagramgen", Version: "test", Toolchain: "test"}
	for _, kind := range []string{"progress", "finding"} {
		t.Run(kind, func(t *testing.T) {
			raw := testModel(t, kind)
			result, err := contract.Assemble(Profiler{}, generator, raw)
			if err != nil {
				t.Fatal(err)
			}
			fileNames := []string{"report.md", "report.pdf", "model.json", contract.ManifestName}
			if len(result.Files) != len(fileNames) {
				t.Fatalf("generated %d files", len(result.Files))
			}
			again, err := contract.Assemble(Profiler{}, generator, result.Files["model.json"])
			if err != nil {
				t.Fatal(err)
			}
			for _, name := range fileNames {
				file := result.Files[name]
				if len(file) == 0 || !bytes.Equal(file, again.Files[name]) {
					t.Errorf("%s missing or changed after regeneration", name)
				}
			}
			if !bytes.HasPrefix(result.Files["report.pdf"], []byte("%PDF-")) {
				t.Fatal("missing PDF signature")
			}
			out := filepath.Join(t.TempDir(), "report")
			if err := contract.Write(out, result.Files); err != nil {
				t.Fatal(err)
			}
			if drift, err := contract.Drift(result.Files, out); err != nil || len(drift) != 0 {
				t.Fatalf("fresh output: drift=%v, err=%v", drift, err)
			}
			if err := os.WriteFile(filepath.Join(out, "report.pdf"), []byte("changed"), 0o600); err != nil {
				t.Fatal(err)
			}
			if drift, err := contract.Drift(result.Files, out); err != nil || len(drift) != 1 || !strings.Contains(drift[0], "report.pdf") {
				t.Fatalf("changed PDF: drift=%v, err=%v", drift, err)
			}
		})
	}
}

func TestProgressComparisons(t *testing.T) {
	m, err := decode(testModel(t, "progress"))
	if err != nil {
		t.Fatal(err)
	}
	markdown := string(renderMarkdown(m.document()))
	for _, expected := range []string{
		"| Verified closures | 1 | 0 | Not comparable |",
		"| Overdue findings | 0 | Not reported | Not comparable |",
	} {
		if !strings.Contains(markdown, expected) {
			t.Errorf("missing row %q", expected)
		}
	}

	p := m.Progress
	for i := range p.Measures {
		p.Measures[i].Comparable = true
	}
	markdown = string(renderMarkdown(m.document()))
	if !strings.Contains(markdown, "| Verified closures | 1 | 0 | \\+1 |") ||
		!strings.Contains(markdown, "| Overdue findings | 0 | Not reported | Not reported |") {
		t.Errorf("incorrect comparable counts:\n%s", markdown)
	}

	p.PreviousPeriod = ""
	if err := p.validate(); err == nil {
		t.Fatal("comparison without previousPeriod was accepted")
	}
	for i := range p.Measures {
		p.Measures[i].Previous = nil
		p.Measures[i].Comparable = false
	}
	if err := p.validate(); err != nil {
		t.Fatal(err)
	}
	markdown = string(renderMarkdown(m.document()))
	if !strings.Contains(markdown, "| Measure | Current |") || strings.Contains(markdown, "| Previous |") {
		t.Errorf("single-period report has comparison columns:\n%s", markdown)
	}
}

func TestStrictModelAndLiteralText(t *testing.T) {
	raw := testModel(t, "finding")
	for _, invalid := range []string{
		strings.Replace(string(raw), "\"record\":", "\"extra\": 1, \"record\":", 1),
		strings.Replace(string(raw), "\"record\":", "\"record\": \"repeat\", \"record\":", 1),
		strings.Replace(string(raw), "\"record\":", "\"record\": null, \"record2\":", 1),
		strings.Replace(string(raw), "Expired records", "Expired\\nrecords", 1),
		strings.Replace(string(raw), "ArchiveRetentionFinding", "Unpaired\\uD800", 1),
	} {
		var refused contract.ModelError
		if _, err := (Profiler{}).Generate([]byte(invalid), contract.Generator{}); !errors.As(err, &refused) {
			t.Errorf("expected model refusal, got %v", err)
		}
	}
	m, err := decode(raw)
	if err != nil {
		t.Fatal(err)
	}
	m.Finding.Evidence[0].Observation = "[label](javascript:example) | <span> *words*"
	report := string(renderMarkdown(m.document()))
	if !strings.Contains(report, `\[label\](javascript:example) \| &lt;span&gt; \*words\*`) {
		t.Fatalf("model string became Markdown syntax:\n%s", report)
	}
	m.Title = "Unsupported \U0001F680"
	_, err = renderPDF(m.document())
	var refused contract.ModelError
	if !errors.As(err, &refused) {
		t.Fatalf("expected a PDF font refusal, got %v", err)
	}
}

func TestEvidenceTablePaginates(t *testing.T) {
	m, err := decode(testModel(t, "finding"))
	if err != nil {
		t.Fatal(err)
	}
	first := m.Finding.Evidence[0]
	for i := 2; i <= 38; i++ {
		m.Finding.Evidence = append(m.Finding.Evidence, evidence{
			ID:          fmt.Sprintf("E-%02d", i),
			Observation: first.Observation,
			Reference:   first.Reference,
		})
	}
	pdf, err := renderPDF(m.document())
	if err != nil {
		t.Fatal(err)
	}
	if bytes.Count(pdf, []byte("/Type /Page\n")) < 2 {
		t.Fatal("long evidence table should span multiple pages")
	}
}
