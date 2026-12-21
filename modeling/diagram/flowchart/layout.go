package flowchart

import (
	"fmt"
	"sort"
	"strings"
)

type point struct{ x, y int }
type box struct{ x, y, w, h int }

func (b box) right() int      { return b.x + b.w }
func (b box) bottom() int     { return b.y + b.h }
func (b box) center() point   { return point{b.x + b.w/2, b.y + b.h/2} }
func (b box) inset(n int) box { return box{b.x + n, b.y + n, b.w - 2*n, b.h - 2*n} }

type placedNode struct {
	node Node
	box  box
}
type laneBand struct {
	label  string
	bounds box
}
type routedFlow struct {
	flow   Flow
	points []point
}
type layout struct {
	drawing box
	nodes   []placedNode
	lanes   []laneBand
	flows   []routedFlow
}

const (
	margin     = 32
	top        = 92
	laneHeader = 132
	clearance  = 18
)

func arrange(m Model) (layout, error) {
	index := map[string]int{}
	lanes := map[string]int{}
	for i, n := range m.Nodes {
		index[n.ID] = i
	}
	for i, lane := range m.Lanes {
		lanes[lane.ID] = i
	}
	out := make([][]int, len(m.Nodes))
	for i, f := range m.Flows {
		out[index[f.From]] = append(out[index[f.From]], i)
	}
	for _, edges := range out {
		// Prefer the affirmative branch for the main row, then use the model's
		// canonical flow order for all other outcomes.
		sort.SliceStable(edges, func(i, j int) bool {
			return strings.EqualFold(m.Flows[edges[i]].Label, "yes") && !strings.EqualFold(m.Flows[edges[j]].Label, "yes")
		})
	}

	var order, finished, edgeOrder []int
	state := make([]int, len(m.Nodes))
	back := make([]bool, len(m.Flows))
	var visit func(int)
	visit = func(n int) {
		state[n] = 1
		order = append(order, n)
		edgeOrder = append(edgeOrder, out[n]...)
		for _, e := range out[n] {
			to := index[m.Flows[e].To]
			switch state[to] {
			case 0:
				visit(to)
			case 1:
				back[e] = true
			}
		}
		state[n] = 2
		finished = append(finished, n)
	}
	for i, n := range m.Nodes {
		if n.Kind == "start" {
			visit(i)
			break
		}
	}
	rank := make([]int, len(m.Nodes))
	for i := len(finished) - 1; i >= 0; i-- {
		n := finished[i]
		for _, e := range out[n] {
			if !back[e] {
				to := index[m.Flows[e].To]
				rank[to] = max(rank[to], rank[n]+1)
			}
		}
	}
	laneRows := make([]int, max(1, len(m.Lanes)))
	stack := map[[2]int]int{}
	row := make([]int, len(m.Nodes))
	lastRank := 0
	for _, i := range order {
		lane := lanes[m.Nodes[i].Lane]
		key := [2]int{lane, rank[i]}
		row[i] = stack[key]
		stack[key]++
		laneRows[lane] = max(laneRows[lane], stack[key])
		lastRank = max(lastRank, rank[i])
	}

	vertical := m.ChartType == "code"
	halfWidth, colStep, rowStep, codeStep := 122, 242, 168, 148
	for _, n := range m.Nodes {
		w, h := shapeSize(n)
		halfWidth = max(halfWidth, (w+1)/2)
		colStep = max(colStep, w+76)
		rowStep = max(rowStep, h+56)
		codeStep = max(codeStep, h+36)
	}
	startX := margin + halfWidth
	if len(m.Lanes) > 0 {
		startX += laneHeader
	}
	l := layout{nodes: make([]placedNode, len(m.Nodes))}
	width := startX + lastRank*colStep + halfWidth + margin
	bandTop := make([]int, len(laneRows)+1)
	bandTop[0] = top
	for i, rows := range laneRows {
		bandTop[i+1] = bandTop[i] + max(1, rows)*rowStep
		if len(m.Lanes) > 0 {
			l.lanes = append(l.lanes, laneBand{m.Lanes[i].Label, box{margin, bandTop[i], width - 2*margin, bandTop[i+1] - bandTop[i]}})
		}
	}
	l.drawing = box{0, 0, width, bandTop[len(laneRows)] + margin}
	if vertical {
		l.drawing.w = 2*(margin+halfWidth) + (laneRows[0]-1)*colStep
		l.drawing.h = top + (lastRank+1)*codeStep + margin
	}
	for i, n := range m.Nodes {
		x := startX + rank[i]*colStep
		y := bandTop[lanes[n.Lane]] + row[i]*rowStep + rowStep/2
		if vertical {
			x = startX + row[i]*colStep
			y = top + rank[i]*codeStep + codeStep/2
		}
		w, h := shapeSize(n)
		l.nodes[i] = placedNode{n, box{x - w/2, y - h/2, w, h}}
	}
	sort.SliceStable(edgeOrder, func(i, j int) bool {
		a, b := edgeOrder[i], edgeOrder[j]
		if back[a] != back[b] {
			return !back[a]
		}
		return rank[index[m.Flows[a].From]] < rank[index[m.Flows[b].From]]
	})
	router := newRouter(l)
	for _, i := range edgeOrder {
		f := m.Flows[i]
		points := router.route(index[f.From], index[f.To], vertical, back[i])
		if len(points) == 0 {
			return layout{}, fmt.Errorf("could not route flow %q", f.ID)
		}
		l.flows = append(l.flows, routedFlow{f, points})
	}
	return l, nil
}

func shapeSize(n Node) (int, int) {
	switch n.Kind {
	case "start", "end":
		return 156, 54
	case "decision":
		lines := wrap(n.Label, 13, 0)
		// Fit every label line inside the diamond at its SVG baseline.
		w, h := 166, 112+28*max(0, len(lines)-4)
		for i, line := range lines {
			baseline := (2*i-len(lines)+1)*7 + 4
			extent := max(14-baseline, baseline+4)
			opening := h - 2*extent
			textWidth := decisionLineWidth(line) + 16
			w = max(w, (textWidth*h+opening-1)/opening)
		}
		return 2 * ((w + 1) / 2), h
	case "connector":
		return 54, 54
	default:
		return 166, 76
	}
}

// Conservative glyph widths for the 14 px sans-serif label. Leave room for
// font fallback and wide glyphs while preserving the usual small diamonds.
func decisionLineWidth(line string) int {
	width := 0
	for _, r := range line {
		switch {
		case strings.ContainsRune(" ilIj.,:!|'`", r):
			width += 5
		case r > 127 || strings.ContainsRune("MW@%mw", r):
			width += 14
		default:
			width += 10
		}
	}
	return width
}

func simplify(points []point) []point {
	var result []point
	for _, p := range points {
		n := len(result)
		if n > 0 && result[n-1] == p {
			continue
		}
		if n > 1 {
			a, b := result[n-2], result[n-1]
			if a.x == b.x && b.x == p.x || a.y == b.y && b.y == p.y {
				result[n-1] = p
				continue
			}
		}
		result = append(result, p)
	}
	return result
}
