package flowchart

import (
	"container/heap"
	"math"
	"slices"
)

type side int

const (
	east side = iota
	south
	west
	north
)

var delta = [...]point{{1, 0}, {0, 1}, {-1, 0}, {0, -1}}

func (s side) opposite() side { return (s + 2) % 4 }

type port struct {
	tip  point
	grid int
}
type track struct {
	to     int
	length int
	used   int
}
type junction struct {
	at     point
	tracks [4]track
	used   int
}
type router struct {
	grid    []junction
	ports   [][4]port
	portUse [][4]int
}

func terminal(n placedNode, d side) point {
	b := n.box
	p := b.center()
	switch d {
	case east:
		p.x = b.right()
	case west:
		p.x = b.x
	case north:
		p.y = b.y
	case south:
		p.y = b.bottom()
	}
	switch n.node.Kind {
	case "input", "output":
		if d == east {
			p.x -= 9
		}
		if d == west {
			p.x += 9
		}
	case "document":
		if d == south {
			p.y -= 10
		}
	}
	// Keep the arrow tip clear of the node outline painted above the edge.
	p.x += 2 * delta[d].x
	p.y += 2 * delta[d].y
	return p
}

func newRouter(l layout) router {
	left := margin
	if len(l.lanes) > 0 {
		left += laneHeader
	}
	xs := []int{left + 10, l.drawing.w - margin - 10}
	ys := []int{top - 18, l.drawing.h - margin + 2}
	for _, band := range l.lanes {
		ys = append(ys, band.bounds.y+8, band.bounds.bottom()-8)
	}
	blocked := make([]box, 0, len(l.nodes))
	for _, n := range l.nodes {
		b := n.box.inset(-clearance)
		c := b.center()
		xs = append(xs, b.x, c.x, b.right())
		ys = append(ys, b.y, c.y, b.bottom())
		blocked = append(blocked, b)
	}
	slices.Sort(xs)
	slices.Sort(ys)
	xs, ys = slices.Compact(xs), slices.Compact(ys)
	at := func(x, y int) int { return y*len(xs) + x }
	free := func(x, y int) bool {
		for _, b := range blocked {
			if 2*b.x < x && x < 2*b.right() && 2*b.y < y && y < 2*b.bottom() {
				return false
			}
		}
		return true
	}
	r := router{grid: make([]junction, len(xs)*len(ys)), ports: make([][4]port, len(l.nodes)), portUse: make([][4]int, len(l.nodes))}
	for y, py := range ys {
		for x, px := range xs {
			j := &r.grid[at(x, y)]
			j.at = point{px, py}
			for d, offset := range delta {
				nx, ny := x+offset.x, y+offset.y
				j.tracks[d].to = -1
				if nx < 0 || nx >= len(xs) || ny < 0 || ny >= len(ys) {
					continue
				}
				qx, qy := xs[nx], ys[ny]
				if free(2*px, 2*py) && free(px+qx, py+qy) && free(2*qx, 2*qy) {
					j.tracks[d] = track{to: at(nx, ny), length: abs(qx-px) + abs(qy-py)}
				}
			}
		}
	}
	for i, n := range l.nodes {
		b := blocked[i]
		c := b.center()
		ports := [4]point{{b.right(), c.y}, {c.x, b.bottom()}, {b.x, c.y}, {c.x, b.y}}
		for d, p := range ports {
			x, _ := slices.BinarySearch(xs, p.x)
			y, _ := slices.BinarySearch(ys, p.y)
			r.ports[i][d] = port{terminal(n, side(d)), at(x, y)}
		}
	}
	return r
}

type step struct{ state, cost int }
type steps []step

func (q steps) Len() int { return len(q) }
func (q steps) Less(i, j int) bool {
	if q[i].cost == q[j].cost {
		return q[i].state < q[j].state
	}
	return q[i].cost < q[j].cost
}
func (q steps) Swap(i, j int) { q[i], q[j] = q[j], q[i] }
func (q *steps) Push(x any)   { *q = append(*q, x.(step)) }
func (q *steps) Pop() any {
	last := len(*q) - 1
	item := (*q)[last]
	*q = (*q)[:last]
	return item
}

func (r *router) route(from, to int, vertical, back bool) []point {
	// Include the incoming direction in each search state so bends, crossings,
	// and shared runs have a cost independent of connector length.
	costs := make([]int, len(r.grid)*4)
	prev := make([]int, len(costs))
	for i := range costs {
		costs[i], prev[i] = math.MaxInt, -1
	}
	preferred := east
	if vertical {
		preferred = south
	}
	if back {
		preferred = preferred.opposite()
	}
	penalty := func(want, actual side) int {
		switch actual {
		case want:
			return 0
		case want.opposite():
			return 80
		default:
			return 24
		}
	}
	q := &steps{}
	for d, p := range r.ports[from] {
		state := p.grid*4 + d
		cost := penalty(preferred, side(d)) + 100*r.portUse[from][d]
		costs[state] = cost
		heap.Push(q, step{state, cost})
	}
	best, bestCost := -1, math.MaxInt
	var entry side
	for q.Len() > 0 {
		item := heap.Pop(q).(step)
		if item.cost != costs[item.state] {
			continue
		}
		if item.cost >= bestCost {
			break
		}
		at, heading := item.state/4, side(item.state%4)
		for d, p := range r.ports[to] {
			// Approach the shape squarely or turn on its clearance boundary.
			if p.grid != at || heading == side(d) {
				continue
			}
			cost := item.cost + penalty(preferred.opposite(), side(d)) + 100*r.portUse[to][d]
			if heading != side(d).opposite() {
				cost += 22
			}
			if cost < bestCost {
				best, bestCost, entry = item.state, cost, side(d)
			}
		}
		for d, e := range r.grid[at].tracks {
			if e.to < 0 || side(d) == heading.opposite() {
				continue
			}
			cost := item.cost + e.length + r.grid[e.to].used*240
			if e.used > 0 {
				cost += e.used * (e.length*2 + 36)
			}
			if side(d) != heading {
				cost += 22
			}
			next := e.to*4 + d
			if cost < costs[next] {
				costs[next], prev[next] = cost, item.state
				heap.Push(q, step{next, cost})
			}
		}
	}
	if best < 0 {
		return nil
	}
	var path []point
	exit := side(0)
	for s := best; s >= 0; s = prev[s] {
		at, d := s/4, side(s%4)
		path = append(path, r.grid[at].at)
		r.grid[at].used++
		if old := prev[s]; old >= 0 {
			r.grid[old/4].tracks[d].used++
			r.grid[at].tracks[d.opposite()].used++
		} else {
			exit = d
		}
	}
	path = append(path, r.ports[from][exit].tip)
	slices.Reverse(path)
	path = append(path, r.ports[to][entry].tip)
	r.portUse[from][exit]++
	r.portUse[to][entry]++
	return simplify(path)
}

func abs(n int) int {
	if n < 0 {
		return -n
	}
	return n
}
