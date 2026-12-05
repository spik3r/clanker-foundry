package securityreport

import (
	"fmt"
	"strconv"
	"strings"
)

type document struct {
	title    string
	metadata []metadataLine
	sections []section
}

type section struct {
	title      string
	paragraphs []paragraph
	table      *table
	note       string
}

type paragraph struct {
	label string
	text  string
}

type metadataLine []paragraph

const metadataSeparator = "   •   "

type table struct {
	headers        []string
	widths         []float64
	rows           [][]string
	measureColumns bool
}

func (m model) document() document {
	if m.Progress != nil {
		return m.Progress.document(m.Title)
	}
	return m.Finding.document(m.Title)
}

func (p progress) document(title string) document {
	d := document{title: title, metadata: []metadataLine{
		metadata("Reporting period", p.Period, "Status", p.Status),
		metadata("Scope", p.Scope, "Prepared by", p.PreparedBy),
	}}
	counts := &table{headers: []string{"Measure", "Current"}, widths: []float64{.78, .22}, measureColumns: true}
	note := p.SnapshotNote
	if p.PreviousPeriod != "" {
		counts.headers = append(counts.headers, "Previous", "Change")
		counts.widths = []float64{.49, .15, .16, .20}
		note = strings.TrimSpace("Previous period " + p.PreviousPeriod + ". " + note)
	}
	for _, m := range p.Measures {
		row := []string{m.Name, count(m.Current)}
		if p.PreviousPeriod != "" {
			row = append(row, count(m.Previous), change(m))
		}
		counts.rows = append(counts.rows, row)
	}
	d.sections = []section{
		{title: "Summary", paragraphs: []paragraph{{text: p.Summary}}},
		{title: "Remediation progress", table: counts, note: note},
	}
	if len(p.Priorities) > 0 {
		t := &table{
			headers: []string{"Finding or action", "Status and next step", "Owner", "Due"},
			widths:  []float64{.30, .39, .16, .15},
		}
		for _, pr := range p.Priorities {
			t.rows = append(t.rows, []string{pr.Item, pr.Status, pr.Owner, pr.Due})
		}
		d.sections = append(d.sections, section{title: "Priority remediation", table: t})
	}
	if len(p.RisksAndDecisions) > 0 {
		d.sections = append(d.sections, textSection("Risks and decisions", p.RisksAndDecisions))
	}
	d.sections = append(d.sections, textSection("Sources", p.Sources))
	return d
}

func (f finding) document(title string) document {
	t := &table{
		headers: []string{"ID", "What it shows", "Restricted reference"},
		widths:  []float64{.10, .52, .38},
	}
	for _, entry := range f.Evidence {
		t.rows = append(t.rows, []string{entry.ID, entry.Observation, entry.Reference})
	}
	return document{
		title: title,
		metadata: []metadataLine{
			metadata("Record", f.Record, "Status", f.Status, "Severity", f.Severity),
			metadata("Affected scope", f.AffectedScope, "Observed on", f.ObservedOn),
		},
		sections: []section{
			{title: "Summary", paragraphs: []paragraph{{text: f.Summary}}},
			{title: "Observed behaviour", paragraphs: []paragraph{{"Expected", f.Expected}, {"Observed", f.Observed}}},
			{title: "Evidence", table: t},
			{title: "Impact and confidence", paragraphs: []paragraph{
				{"Confirmed", f.Confirmed}, {"Potential", f.Potential}, {"Unknown", f.Unknown}, {"Severity basis", f.SeverityBasis},
			}},
			{title: "Remediation and verification", paragraphs: []paragraph{
				{"Recommended fix", f.RecommendedFix}, {"Fix acceptance", f.FixAcceptance}, {"Owner and target date", f.OwnerAndTarget},
			}},
		},
	}
}

func metadata(pairs ...string) metadataLine {
	var line metadataLine
	for i := 0; i < len(pairs); i += 2 {
		line = append(line, paragraph{label: pairs[i], text: pairs[i+1]})
	}
	return line
}

func (line metadataLine) text() string {
	parts := make([]string, 0, len(line))
	for _, field := range line {
		parts = append(parts, field.label+"  "+field.text)
	}
	return strings.Join(parts, metadataSeparator)
}

func textSection(title string, lines []string) section {
	s := section{title: title}
	for _, line := range lines {
		s.paragraphs = append(s.paragraphs, paragraph{text: line})
	}
	return s
}

func count(value *int64) string {
	if value == nil {
		return "Not reported"
	}
	return strconv.FormatInt(*value, 10)
}

func change(m measure) string {
	if !m.Comparable {
		return "Not comparable"
	}
	if m.Current == nil || m.Previous == nil {
		return "Not reported"
	}
	delta := *m.Current - *m.Previous
	if delta > 0 {
		return fmt.Sprintf("+%d", delta)
	}
	return strconv.FormatInt(delta, 10)
}

var escapeInline = strings.NewReplacer(
	"&", "&amp;", "<", "&lt;", ">", "&gt;",
	"\\", "\\\\", "`", "\\`", "*", "\\*", "_", "\\_",
	"[", "\\[", "]", "\\]", "|", "\\|", "#", "\\#", "!", "\\!", "~", "\\~",
)

func literal(text string) string {
	escaped := escapeInline.Replace(text)
	if strings.HasPrefix(escaped, "-") || strings.HasPrefix(escaped, "+") || strings.HasPrefix(escaped, "=") {
		return "\\" + escaped
	}
	i := strings.IndexFunc(escaped, func(r rune) bool { return r < '0' || r > '9' })
	if i > 0 && (escaped[i] == '.' || escaped[i] == ')') &&
		(i+1 == len(escaped) || escaped[i+1] == ' ') {
		return escaped[:i] + "\\" + escaped[i:]
	}
	return escaped
}

func renderMarkdown(d document) []byte {
	var out strings.Builder
	fmt.Fprintf(&out, "# %s\n\n", literal(d.title))
	for _, meta := range d.metadata {
		fmt.Fprintf(&out, "%s\n\n", literal(meta.text()))
	}
	for _, s := range d.sections {
		fmt.Fprintf(&out, "## %s\n\n", s.title)
		for _, p := range s.paragraphs {
			if p.text == "" {
				continue
			}
			if p.label != "" {
				fmt.Fprintf(&out, "**%s**  ", p.label)
			}
			fmt.Fprintf(&out, "%s\n\n", literal(p.text))
		}
		if s.table != nil {
			markdownTable(&out, s.table)
		}
		if s.note != "" {
			fmt.Fprintf(&out, "%s\n\n", literal(s.note))
		}
	}
	return []byte(strings.TrimRight(out.String(), "\n") + "\n")
}

func markdownTable(out *strings.Builder, t *table) {
	markdownRow(out, t.headers)
	separator := " --- |"
	if t.measureColumns {
		separator = " ---: |"
	}
	out.WriteString("| --- |" + strings.Repeat(separator, len(t.headers)-1) + "\n")
	for _, row := range t.rows {
		markdownRow(out, row)
	}
	out.WriteByte('\n')
}

func markdownRow(out *strings.Builder, row []string) {
	out.WriteByte('|')
	for _, cell := range row {
		fmt.Fprintf(out, " %s |", literal(cell))
	}
	out.WriteByte('\n')
}
