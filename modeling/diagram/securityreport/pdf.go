package securityreport

import (
	"bytes"
	"fmt"
	"math"
	"strings"
	"time"

	"github.com/go-pdf/fpdf"
	"github.com/spik3r/clanker-foundry/modeling/diagram/contract"
	"golang.org/x/image/font/gofont/gobold"
	"golang.org/x/image/font/gofont/goregular"
	"golang.org/x/image/font/sfnt"
)

const (
	margin        = 54.0
	top           = 52.0
	bottom        = 738.0
	textWidth     = 504.0
	tablePadX     = 6.0
	tablePadY     = 5.0
	tableLeading  = 13.0
	paragraphLead = 14.0
	paragraphGap  = 6.0
)

type pdfReport struct {
	*fpdf.Fpdf
	regular *sfnt.Font
	bold    *sfnt.Font
	glyphs  sfnt.Buffer
}

func renderPDF(d document) ([]byte, error) {
	regular, err := sfnt.Parse(goregular.TTF)
	if err != nil {
		return nil, err
	}
	bold, err := sfnt.Parse(gobold.TTF)
	if err != nil {
		return nil, err
	}
	p := &pdfReport{Fpdf: fpdf.New("P", "pt", "Letter", ""), regular: regular, bold: bold}
	// The generator contract compares exact bytes across independent processes.
	stamp := time.Unix(0, 0).UTC()
	p.SetCreationDate(stamp)
	p.SetModificationDate(stamp)
	p.SetCatalogSort(true)
	p.SetTitle(d.title, true)
	p.SetMargins(margin, top, margin)
	p.SetCellMargin(0)
	p.SetAutoPageBreak(false, 0)
	p.AddUTF8FontFromBytes("Go", "", goregular.TTF)
	p.AddUTF8FontFromBytes("Go", "B", gobold.TTF)
	p.SetFooterFunc(func() {
		p.SetY(-32)
		p.SetFont("Go", "", 9)
		p.SetTextColor(66, 80, 100)
		p.CellFormat(textWidth, 12, fmt.Sprintf("Page %d", p.PageNo()), "", 0, "R", false, 0, "")
	})

	p.AddPage()
	p.SetFont("Go", "B", 27)
	title := p.split(d.title, textWidth, true)
	if len(title) > 1 {
		p.SetFont("Go", "B", 24)
		if compact := p.split(d.title, textWidth, true); len(compact) == 1 {
			title = compact
		} else {
			p.SetFont("Go", "B", 27)
		}
	}
	p.SetTextColor(0, 0, 0)
	p.lines(title, margin, 31, textWidth, "L")
	p.Ln(10)
	p.SetFont("Go", "", 10)
	p.SetTextColor(66, 80, 100)
	for _, line := range d.metadata {
		p.lines(p.split(line.text(), textWidth, false), margin, 13, textWidth, "L")
		p.Ln(3)
	}

	for _, section := range d.sections {
		p.section(section)
	}
	if p.Error() != nil {
		return nil, p.Error()
	}
	var out bytes.Buffer
	if err := p.Output(&out); err != nil {
		return nil, err
	}
	return out.Bytes(), nil
}

func (p *pdfReport) section(s section) {
	const headingSpace = 32.0
	required := headingSpace
	splitFirst := false
	if s.table != nil {
		required += p.measureRow(s.table.headers, s.table.widths, true).height
		required += p.measureRow(s.table.rows[0], s.table.widths, false).height
	}
	for _, paragraph := range s.paragraphs {
		if paragraph.text != "" {
			height := p.measureParagraph(paragraph).height
			splitFirst = headingSpace+height > bottom-top
			if splitFirst {
				// The whole paragraph cannot fit with its heading, even on a fresh page.
				height = paragraphLead
			}
			required += height
			break
		}
	}
	p.reserve(required)
	p.Ln(11)
	p.SetFont("Go", "B", 15)
	p.SetTextColor(0, 0, 0)
	p.CellFormat(textWidth, 17, s.title, "", 1, "L", false, 0, "")
	p.Ln(4)

	for _, paragraph := range s.paragraphs {
		if paragraph.text != "" {
			p.writeParagraph(p.measureParagraph(paragraph), splitFirst)
			splitFirst = false
		}
	}
	if s.table != nil {
		p.writeTable(s.table)
	}
	if s.note != "" {
		p.Ln(5)
		p.SetFont("Go", "", 10)
		lines := p.split(s.note, textWidth, false)
		p.reserve(float64(len(lines)) * 13)
		p.SetTextColor(66, 80, 100)
		p.lines(lines, margin, 13, textWidth, "L")
	}
}

type pdfParagraph struct {
	label      string
	labelWidth float64
	lines      []string
	height     float64
}

func (p *pdfReport) measureParagraph(paragraph paragraph) pdfParagraph {
	r := pdfParagraph{}
	p.SetFont("Go", "B", 11)
	if paragraph.label != "" {
		r.label = paragraph.label + "  "
		r.labelWidth = p.GetStringWidth(r.label)
	}
	p.SetFont("Go", "", 11)
	r.lines = p.split(paragraph.text, textWidth-r.labelWidth, false)
	r.height = float64(len(r.lines))*paragraphLead + paragraphGap
	return r
}

func (p *pdfReport) writeParagraph(paragraph pdfParagraph, keepWithHeading bool) {
	paginate := keepWithHeading || paragraph.height > bottom-top
	if paginate {
		p.reserve(paragraphLead)
	} else {
		p.reserve(paragraph.height)
	}
	p.SetTextColor(0, 0, 0)
	y := p.GetY()
	if paragraph.labelWidth != 0 {
		p.SetXY(margin, y)
		p.SetFont("Go", "B", 11)
		p.CellFormat(paragraph.labelWidth, paragraphLead, paragraph.label, "", 0, "L", false, 0, "")
	}
	p.SetFont("Go", "", 11)
	p.SetY(y)
	x, width := margin+paragraph.labelWidth, textWidth-paragraph.labelWidth
	if paginate {
		for _, line := range paragraph.lines {
			if p.GetY()+paragraphLead > bottom {
				p.AddPage()
				p.SetFont("Go", "", 11)
				p.SetTextColor(0, 0, 0)
			}
			p.lines([]string{line}, x, paragraphLead, width, "L")
		}
	} else {
		p.lines(paragraph.lines, x, paragraphLead, width, "L")
	}
	p.Ln(paragraphGap)
}

type pdfRow struct {
	lines  [][]string
	height float64
}

func (p *pdfReport) measureRow(cells []string, widths []float64, header bool) pdfRow {
	p.tableFont(header)
	row := pdfRow{height: tableLeading + 2*tablePadY}
	for i, cell := range cells {
		lines := p.split(cell, widths[i]*textWidth-2*tablePadX, header)
		row.height = math.Max(row.height, float64(len(lines))*tableLeading+2*tablePadY)
		row.lines = append(row.lines, lines)
	}
	return row
}

func (p *pdfReport) writeTable(t *table) {
	header := p.measureRow(t.headers, t.widths, true)
	p.writeRow(header, t, true, false)
	for i, cells := range t.rows {
		row := p.measureRow(cells, t.widths, false)
		if p.GetY()+row.height > bottom {
			p.AddPage()
			p.writeRow(header, t, true, false)
		}
		p.writeRow(row, t, false, i%2 == 0)
	}
}

func (p *pdfReport) writeRow(row pdfRow, t *table, header, shaded bool) {
	x, y := margin, p.GetY()
	p.tableFont(header)
	p.SetDrawColor(217, 217, 217)
	p.SetLineWidth(.4)
	p.SetTextColor(0, 0, 0)
	p.SetFillColor(255, 255, 255)
	if header {
		p.SetTextColor(255, 255, 255)
		p.SetFillColor(35, 53, 75)
	} else if shaded {
		p.SetFillColor(243, 246, 249)
	}
	for i, lines := range row.lines {
		// Round the width before x += width. The explicit conversion prevents
		// a fused multiply-add from changing PDF centipoint rounding.
		// See https://go.dev/ref/spec#Floating-point_operators.
		width := float64(t.widths[i] * textWidth)
		p.Rect(x, y, width, row.height, "DF")
		p.SetY(y + (row.height-float64(len(lines))*tableLeading)/2)
		alignment := "L"
		if t.measureColumns && i > 0 {
			alignment = "C"
		}
		p.lines(lines, x+tablePadX, tableLeading, width-2*tablePadX, alignment)
		x += width
	}
	p.SetY(y + row.height)
}

func (p *pdfReport) tableFont(header bool) {
	if header {
		p.SetFont("Go", "B", 10)
		return
	}
	p.SetFont("Go", "", 10)
}

func (p *pdfReport) reserve(height float64) {
	if p.GetY()+height > bottom {
		p.AddPage()
	}
}

func (p *pdfReport) lines(lines []string, x, height, width float64, align string) {
	for _, line := range lines {
		p.SetX(x)
		p.CellFormat(width, height, line, "", 1, align, false, 0, "")
	}
}

func (p *pdfReport) split(text string, width float64, bold bool) []string {
	font := p.regular
	if bold {
		font = p.bold
	}
	for _, r := range text {
		glyph, err := font.GlyphIndex(&p.glyphs, r)
		if err != nil {
			p.SetError(err)
			return nil
		}
		if glyph == 0 || r > 0xffff {
			p.SetError(contract.Refuse("report PDF font cannot represent %U", r))
			return nil
		}
	}
	lines := p.SplitText(text, width)
	for i, line := range lines {
		lines[i] = strings.TrimRight(line, " ")
	}
	return lines
}
