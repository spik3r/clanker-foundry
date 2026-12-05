package securityreport

import (
	"archive/zip"
	"bytes"
	"compress/zlib"
	"encoding/json"
	"encoding/xml"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"slices"
	"strconv"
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
			fileNames := []string{"report.docx", "report.md", "report.pdf", "model.json", contract.ManifestName}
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
			model, err := decode(raw)
			if err != nil {
				t.Fatal(err)
			}
			checkWord(t, result.Files["report.docx"], model.document())
			out := filepath.Join(t.TempDir(), "report")
			if err := contract.Write(out, result.Files); err != nil {
				t.Fatal(err)
			}
			if drift, err := contract.Drift(result.Files, out); err != nil || len(drift) != 0 {
				t.Fatalf("fresh output: drift=%v, err=%v", drift, err)
			}
			for _, name := range []string{"report.docx", "report.md", "report.pdf"} {
				path := filepath.Join(out, name)
				if err := os.WriteFile(path, []byte("changed"), 0o600); err != nil {
					t.Fatal(err)
				}
				if drift, err := contract.Drift(result.Files, out); err != nil || !slices.Equal(drift, []string{"drift: modified " + name}) {
					t.Fatalf("changed %s: drift=%v, err=%v", name, drift, err)
				}
				if err := os.WriteFile(path, result.Files[name], 0o600); err != nil {
					t.Fatal(err)
				}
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
	m.Title = `Café & <Scope> "review"`
	word, err := renderWord(m.document())
	if err != nil {
		t.Fatal(err)
	}
	checkWord(t, word, m.document())
	m.Title = "Unsupported \U0001F680"
	_, err = renderPDF(m.document())
	var refused contract.ModelError
	if !errors.As(err, &refused) {
		t.Fatalf("expected a PDF font refusal, got %v", err)
	}
}

func TestMarkdownKeepsBareOrderedMarkersLiteral(t *testing.T) {
	model, err := decode(testModel(t, "progress"))
	if err != nil {
		t.Fatal(err)
	}
	model.Progress.Sources = []string{"1.", "2)", "1. example", "1.25", "2)note", "42"}
	raw, err := json.Marshal(model)
	if err != nil {
		t.Fatal(err)
	}
	result, err := contract.Assemble(Profiler{}, contract.Generator{ID: "diagramgen", Version: "test", Toolchain: "test"}, raw)
	if err != nil {
		t.Fatal(err)
	}
	_, sources, ok := strings.Cut(string(result.Files["report.md"]), "\n## Sources\n\n")
	if !ok {
		t.Fatal("generated report is missing Sources")
	}
	sources, _, _ = strings.Cut(sources, "\n## ")
	want := "1\\.\n\n2\\)\n\n1\\. example\n\n1.25\n\n2)note\n\n42"
	if got := strings.TrimRight(sources, "\n"); got != want {
		t.Errorf("generated Sources paragraphs\ngot: %q\nwant: %q", got, want)
	}
}

func checkWord(t *testing.T, data []byte, d document) {
	t.Helper()
	archive, err := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	if err != nil {
		t.Fatal(err)
	}
	parts := make(map[string][]byte)
	for _, entry := range archive.File {
		file, err := entry.Open()
		if err != nil {
			t.Fatal(err)
		}
		raw, err := io.ReadAll(file)
		file.Close()
		if err != nil {
			t.Fatal(err)
		}
		parts[entry.Name] = raw
	}
	body := parts["word/document.xml"]
	var got []string
	decoder := xml.NewDecoder(bytes.NewReader(body))
	for {
		token, err := decoder.Token()
		if err == io.EOF {
			break
		}
		if err != nil {
			t.Fatal(err)
		}
		start, ok := token.(xml.StartElement)
		if !ok || start.Name.Space != wordNamespace || start.Name.Local != "p" {
			continue
		}
		var paragraph struct {
			Runs []struct {
				Text string `xml:"t"`
			} `xml:"r"`
		}
		if err := decoder.DecodeElement(&paragraph, &start); err != nil {
			t.Fatal(err)
		}
		var text strings.Builder
		for _, run := range paragraph.Runs {
			text.WriteString(run.Text)
		}
		got = append(got, text.String())
	}
	want := []string{d.title}
	for _, line := range d.metadata {
		want = append(want, line.text())
	}
	tables := 0
	for _, section := range d.sections {
		want = append(want, section.title)
		for _, paragraph := range section.paragraphs {
			if paragraph.text == "" {
				continue
			}
			text := paragraph.text
			if paragraph.label != "" {
				text = paragraph.label + "  " + text
			}
			want = append(want, text)
		}
		if section.table != nil {
			tables++
			want = append(want, section.table.headers...)
			for _, row := range section.table.rows {
				want = append(want, row...)
			}
		}
		if section.note != "" {
			want = append(want, section.note)
		}
	}
	if !slices.Equal(want, got) {
		t.Errorf("Word report text\ngot: %q\nwant: %q", got, want)
	}
	if bytes.Count(body, []byte(`<w:pStyle w:val="Heading1"/>`)) != len(d.sections) ||
		bytes.Count(body, []byte(`<w:tblHeader/>`)) != tables ||
		!bytes.Contains(parts["word/footer1.xml"], []byte(`w:instr="PAGE"`)) {
		t.Error("missing native Word headings, repeating table headers or page field")
	}
}

func TestProgressPDFCenteredHeaderPositions(t *testing.T) {
	m, err := decode(testModel(t, "progress"))
	if err != nil {
		t.Fatal(err)
	}
	pdf, err := renderPDF(m.document())
	if err != nil {
		t.Fatal(err)
	}
	// The first stream in this one-page fixture is the page content,
	// before FPDF writes its font streams.
	_, stream, ok := bytes.Cut(pdf, []byte("\nstream\n"))
	if !ok {
		t.Fatal("missing progress page stream")
	}
	reader, err := zlib.NewReader(bytes.NewReader(stream))
	if err != nil {
		t.Fatal(err)
	}
	defer reader.Close()
	page, err := io.ReadAll(reader)
	if err != nil {
		t.Fatal(err)
	}
	for _, header := range []struct{ label, x string }{
		{"Current", "320.71"},
		{"Previous", "395.71"},
		{"Change", "489.27"},
	} {
		// Header labels are ASCII text encoded as UTF-16BE in the PDF.
		marker := []byte(" Td (")
		for _, ch := range []byte(header.label) {
			marker = append(marker, 0, ch)
		}
		marker = append(marker, ')')
		i := bytes.Index(page, marker)
		if i < 0 {
			t.Fatalf("missing PDF header %q", header.label)
		}
		line := page[bytes.LastIndexByte(page[:i], '\n')+1 : i]
		fields := bytes.Fields(line)
		if len(fields) < 3 || string(fields[len(fields)-3]) != "BT" || string(fields[len(fields)-2]) != header.x {
			t.Errorf("PDF header %q: want x = %s, got %q", header.label, header.x, line)
		}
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

type pdfTextPosition struct {
	page int
	y    float64
}

func pdfTextPositionFor(t *testing.T, pdf []byte, text string) pdfTextPosition {
	t.Helper()
	count := bytes.Count(pdf, []byte("/Type /Page\n"))
	// FPDF writes the page-content streams before the font streams.
	streams := bytes.SplitN(pdf, []byte("\nstream\n"), count+2)
	if count == 0 || len(streams) <= count {
		t.Fatal("missing PDF page streams")
	}
	var marker []byte
	for _, ch := range []byte(text) {
		marker = append(marker, 0, ch)
	}
	var positions []pdfTextPosition
	for i := 1; i <= count; i++ {
		reader, err := zlib.NewReader(bytes.NewReader(streams[i]))
		if err != nil {
			t.Fatal(err)
		}
		body, err := io.ReadAll(reader)
		reader.Close()
		if err != nil {
			t.Fatal(err)
		}
		for offset := 0; offset < len(body); {
			hit := bytes.Index(body[offset:], marker)
			if hit < 0 {
				break
			}
			hit += offset
			line := body[bytes.LastIndexByte(body[:hit], '\n')+1 : hit]
			command := bytes.LastIndex(line, []byte(" Td ("))
			if command < 0 {
				t.Fatalf("no text coordinates for %q", text)
			}
			fields := bytes.Fields(line[:command])
			if len(fields) < 3 || string(fields[len(fields)-3]) != "BT" {
				t.Fatalf("unexpected text coordinates for %q", text)
			}
			y, err := strconv.ParseFloat(string(fields[len(fields)-1]), 64)
			if err != nil {
				t.Fatal(err)
			}
			positions = append(positions, pdfTextPosition{i, 792 - y})
			offset = hit + len(marker)
		}
	}
	if len(positions) != 1 {
		t.Fatalf("wanted one visible-body text operator for %q, got %v", text, positions)
	}
	if pos := positions[0]; pos.y < top || pos.y > bottom {
		t.Errorf("text %q outside body on page %d: y=%.2f", text, pos.page, pos.y)
	}
	return positions[0]
}

func TestFindingPDFPaginatesLongParagraphs(t *testing.T) {
	for _, tc := range []struct {
		name, label, tail string
		lines, fill       int
		keepHeading       bool
	}{
		{"long", "Owner and target date", "TAILVISIBLE927", 56, 18, false},
		{"near47", "Recommended fix", "NEARTAIL847", 47, 20, true},
		{"near48", "Recommended fix", "NEARTAIL848", 48, 20, true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			model, err := decode(testModel(t, "finding"))
			if err != nil {
				t.Fatal(err)
			}
			word := strings.Repeat("W", tc.fill)
			tokens := make([]string, 0, tc.lines+1)
			for i := 1; i <= tc.lines; i++ {
				tokens = append(tokens, fmt.Sprintf("%s%02d", word, i))
			}
			paragraph := strings.Join(append(tokens, tc.tail), " ")
			if tc.keepHeading {
				model.Finding.RecommendedFix = paragraph
			} else {
				model.Finding.OwnerAndTarget = paragraph
			}
			if err := model.Finding.validate(); err != nil {
				t.Fatal(err)
			}
			pdf, err := renderPDF(model.document())
			if err != nil {
				t.Fatal(err)
			}
			first := pdfTextPositionFor(t, pdf, tokens[0])
			tail := pdfTextPositionFor(t, pdf, tc.tail)
			label := pdfTextPositionFor(t, pdf, tc.label)
			if label != first || tail.page <= first.page {
				t.Errorf("paragraph not continued after labeled first line: label=%+v first=%+v tail=%+v", label, first, tail)
			}
			if tc.keepHeading {
				heading := pdfTextPositionFor(t, pdf, "Remediation and verification")
				if heading.page != first.page || heading.y >= first.y {
					t.Errorf("heading separated from first line: heading=%+v first=%+v", heading, first)
				}
			}
		})
	}
}
