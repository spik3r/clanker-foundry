package securityreport

import (
	"archive/zip"
	"bytes"
	_ "embed"
	"encoding/xml"
	"fmt"
	"math"
	"strings"
	"time"
)

// The editable masters share these named paragraph and table styles.
//
//go:embed word-styles.xml
var wordStyles string

const wordNamespace = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
const officeRelationships = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
const packageRelationships = "http://schemas.openxmlformats.org/package/2006/relationships"

// The 7-inch text width and Letter margins match the editable masters.
const wordTextWidth = 10080

const wordContentTypes = xml.Header + `<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
</Types>`

const wordRootRelationships = xml.Header + `<Relationships xmlns="` + packageRelationships + `">
  <Relationship Id="rIdDocument" Type="` + officeRelationships + `/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rIdCore" Type="` + packageRelationships + `/metadata/core-properties" Target="docProps/core.xml"/>
</Relationships>`

const wordDocumentRelationships = xml.Header + `<Relationships xmlns="` + packageRelationships + `">
  <Relationship Id="rIdStyles" Type="` + officeRelationships + `/styles" Target="styles.xml"/>
  <Relationship Id="rIdSettings" Type="` + officeRelationships + `/settings" Target="settings.xml"/>
  <Relationship Id="rIdFooter" Type="` + officeRelationships + `/footer" Target="footer1.xml"/>
</Relationships>`

const wordSettings = xml.Header + `<w:settings xmlns:w="` + wordNamespace + `">
  <w:updateFields w:val="true"/>
  <w:compat>
    <w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="14"/>
  </w:compat>
</w:settings>`

const wordFooter = xml.Header + `<w:ftr xmlns:w="` + wordNamespace + `">
  <w:p>
    <w:pPr><w:pStyle w:val="Footer"/><w:jc w:val="right"/></w:pPr>
    <w:r><w:t xml:space="preserve">Page </w:t></w:r>
    <w:fldSimple w:instr="PAGE" w:dirty="true"><w:r><w:t>1</w:t></w:r></w:fldSimple>
  </w:p>
</w:ftr>`

const wordSection = `<w:sectPr>
  <w:footerReference w:type="default" r:id="rIdFooter"/>
  <w:pgSz w:w="12240" w:h="15840"/>
  <w:pgMar w:top="1037" w:right="1080" w:bottom="1037" w:left="1080" w:header="720" w:footer="518" w:gutter="0"/>
  <w:cols w:space="720"/>
  <w:docGrid w:linePitch="360"/>
</w:sectPr>`

func renderWord(d document) ([]byte, error) {
	var out bytes.Buffer
	archive := zip.NewWriter(&out)
	// A fixed part order and valid fixed ZIP timestamps keep check byte-exact.
	parts := []struct {
		name string
		data string
	}{
		{"[Content_Types].xml", wordContentTypes},
		{"_rels/.rels", wordRootRelationships},
		{"docProps/core.xml", wordProperties(d.title)},
		{"word/document.xml", wordBody(d)},
		{"word/_rels/document.xml.rels", wordDocumentRelationships},
		{"word/styles.xml", wordStyles},
		{"word/settings.xml", wordSettings},
		{"word/footer1.xml", wordFooter},
	}
	for _, part := range parts {
		entry, err := archive.CreateHeader(&zip.FileHeader{
			Name: part.name, Method: zip.Deflate, Modified: time.Date(1980, 1, 1, 0, 0, 0, 0, time.UTC),
		})
		if err != nil {
			return nil, fmt.Errorf("Word part %s: %w", part.name, err)
		}
		if _, err := entry.Write([]byte(part.data)); err != nil {
			return nil, fmt.Errorf("Word part %s: %w", part.name, err)
		}
	}
	if err := archive.Close(); err != nil {
		return nil, fmt.Errorf("finish Word document: %w", err)
	}
	return out.Bytes(), nil
}

func wordProperties(title string) string {
	var out strings.Builder
	out.WriteString(xml.Header + `<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>`)
	_ = xml.EscapeText(&out, []byte(title))
	out.WriteString(`</dc:title></cp:coreProperties>`)
	return out.String()
}

type wordContent struct {
	strings.Builder
}

func wordBody(d document) string {
	var out wordContent
	out.WriteString(xml.Header + `<w:document xmlns:w="` + wordNamespace + `" xmlns:r="` + officeRelationships + `"><w:body>`)
	out.paragraph("Title", d.title)
	for _, line := range d.metadata {
		out.startParagraph("ReportMetadata", false, false)
		for i, field := range line {
			if i > 0 {
				out.run(metadataSeparator, false)
			}
			out.labelled(field)
		}
		out.WriteString(`</w:p>`)
	}
	for _, section := range d.sections {
		out.paragraph("Heading1", section.title)
		for _, paragraph := range section.paragraphs {
			if paragraph.text == "" {
				continue
			}
			out.startParagraph("Normal", false, false)
			out.labelled(paragraph)
			out.WriteString(`</w:p>`)
		}
		if section.table != nil {
			out.table(section.table, section.note != "")
		}
		if section.note != "" {
			out.paragraph("ReportSourceNote", section.note)
		}
	}
	out.WriteString(wordSection + `</w:body></w:document>`)
	return out.String()
}

func (out *wordContent) paragraph(style, text string) {
	out.startParagraph(style, false, false)
	out.run(text, false)
	out.WriteString(`</w:p>`)
}

func (out *wordContent) startParagraph(style string, keepNext, centred bool) {
	out.WriteString(`<w:p><w:pPr><w:pStyle w:val="` + style + `"/>`)
	if keepNext {
		out.WriteString(`<w:keepNext/>`)
	}
	if centred {
		out.WriteString(`<w:jc w:val="center"/>`)
	}
	out.WriteString(`</w:pPr>`)
}

func (out *wordContent) labelled(p paragraph) {
	if p.label != "" {
		out.run(p.label+"  ", true)
	}
	out.run(p.text, false)
}

func (out *wordContent) run(text string, bold bool) {
	out.WriteString(`<w:r>`)
	if bold {
		out.WriteString(`<w:rPr><w:b/></w:rPr>`)
	}
	out.WriteString(`<w:t xml:space="preserve">`)
	_ = xml.EscapeText(&out.Builder, []byte(text))
	out.WriteString(`</w:t></w:r>`)
}

func (out *wordContent) table(t *table, hasNote bool) {
	fmt.Fprintf(out, `<w:tbl><w:tblPr><w:tblStyle w:val="ReportTable"/><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>`, wordTextWidth)
	widths := make([]int, len(t.widths))
	remaining := wordTextWidth
	for i, fraction := range t.widths {
		width := int(math.Round(fraction * wordTextWidth))
		if i == len(widths)-1 {
			width = remaining
		}
		widths[i] = width
		remaining -= width
		fmt.Fprintf(out, `<w:gridCol w:w="%d"/>`, width)
	}
	out.WriteString(`</w:tblGrid>`)
	out.tableRow(t.headers, widths, true, true, t.measureColumns)
	for i, row := range t.rows {
		out.tableRow(row, widths, false, hasNote && i == len(t.rows)-1, t.measureColumns)
	}
	out.WriteString(`</w:tbl>`)
}

func (out *wordContent) tableRow(values []string, widths []int, header, keepNext, measureColumns bool) {
	out.WriteString(`<w:tr><w:trPr><w:cantSplit/>`)
	style := "ReportTableText"
	if header {
		out.WriteString(`<w:tblHeader/>`)
		style = "ReportTableHeader"
	}
	out.WriteString(`</w:trPr>`)
	for i, value := range values {
		fmt.Fprintf(out, `<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>`, widths[i])
		out.startParagraph(style, keepNext, measureColumns && i > 0)
		out.run(value, false)
		out.WriteString(`</w:p></w:tc>`)
	}
	out.WriteString(`</w:tr>`)
}
