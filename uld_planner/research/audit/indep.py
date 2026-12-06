"""Audit of 6 December 2026: independent implementation of Algorithms 1 and 2.

Written ONLY from the pseudocode and the definitions of ``claude/heuristicos-pseudocodigos.md``
(sections 1 to 3). It imports nothing from ``uld_planner``. If it reproduces the plans of the
package box by box, the pseudocode and the definitions are enough to explain the code
(``compare.py`` runs the comparison; ``claude/auditoria-heuristicos.md`` has the results).
"""
from dataclasses import dataclass
EPS = 1e-6

@dataclass(frozen=True)
class T:               # box type
    id: str; l: float; w: float; h: float; kg: float; prio: int = 0; val: float = 1.0
    @property
    def vol(self): return self.l * self.w * self.h

class Col:             # column: surface (dx, dy) at (x, y), height z, type of the box on top
    __slots__ = ("x", "y", "dx", "dy", "z", "top")
    def __init__(s, x, y, dx, dy, z, top): s.x, s.y, s.dx, s.dy, s.z, s.top = x, y, dx, dy, z, top
    def copy(s): return Col(s.x, s.y, s.dx, s.dy, s.z, s.top)

class Row:             # row of the floor: starts at x, depth, next free position along the width
    __slots__ = ("x", "depth", "ynext")
    def __init__(s, x, depth, ynext): s.x, s.depth, s.ynext = x, depth, ynext
    def copy(s): return Row(s.x, s.depth, s.ynext)

class Contour:
    def __init__(s, L, W, bands, cap):
        s.L, s.W, s.bands, s.cap = L, W, bands, cap
        s.rows, s.cols, s.boxes, s.kg, s.nfixed = [], [], [], 0.0, 0   # boxes: (type, x, y, z, dx, dy, dz, kg)
    def copy(s):
        c = Contour(s.L, s.W, s.bands, s.cap)
        c.rows, c.cols, c.boxes, c.kg, c.nfixed = [r.copy() for r in s.rows], [k.copy() for k in s.cols], list(s.boxes), s.kg, s.nfixed
        return c
    def cg(s):
        w = sum(b[7] for b in s.boxes)
        return (sum(b[7] * (b[1] + b[4] / 2) for b in s.boxes) / w, sum(b[7] * (b[2] + b[5] / 2) for b in s.boxes) / w)
    def volume(s): return sum(b[4] * b[5] * b[6] for b in s.boxes)

class State:
    def __init__(s, contours, P): s.contours, s.P = contours, P
    def copy(s): return State([c.copy() for c in s.contours], s.P)
    def total(s): return sum(c.kg for c in s.contours)

# ----- "When a box fits" (section 1.3) -------------------------------------------------
def band_limit(c, ztop):
    for zto, bw in c.bands:
        if ztop <= zto + 1e-9: return bw
    return -1.0                                   # above the contour
def inside(c, x, y, z, dx, dy, dz):               # shape test
    return x >= -EPS and y >= -EPS and x + dx <= c.L + EPS and y + dy <= band_limit(c, z + dz) + EPS
def weight_ok(S, c, kg):                          # weight test
    return c.kg + kg <= c.cap + EPS and S.total() + kg <= S.P + EPS
def floor_spot(c, t):                             # room and shape tests on the floor
    orients = sorted({(t.l, t.w), (t.w, t.l)}, key=lambda o: -o[0])     # longer side along the length first
    for r in c.rows:                              # first row with room
        for dx, dy in orients:
            if dx <= r.depth + EPS and r.ynext + dy <= c.W + EPS and inside(c, r.x, r.ynext, 0.0, dx, dy, t.h):
                return r, r.x, r.ynext, dx, dy
    x = c.rows[-1].x + c.rows[-1].depth if c.rows else 0.0             # otherwise a new row
    for dx, dy in orients:
        if x + dx <= c.L + EPS and inside(c, x, 0.0, 0.0, dx, dy, t.h):
            return None, x, 0.0, dx, dy
    return None
def col_orient(c, k, t):                          # support and shape tests on a column
    for dx, dy in ((t.l, t.w), (t.w, t.l)):
        if dx <= k.dx + EPS and dy <= k.dy + EPS and inside(c, k.x, k.y, k.z, dx, dy, t.h):
            return dx, dy
    return None
def fits_on_floor(S, c, t): return weight_ok(S, c, t.kg) and floor_spot(c, t) is not None
def fits_on_column(S, c, k, t): return weight_ok(S, c, t.kg) and col_orient(c, k, t) is not None

def put_floor(c, t):
    r, x, y, dx, dy = floor_spot(c, t)
    if r is None: c.rows.append(Row(x, dx, y + dy))
    else: r.ynext = y + dy
    k = Col(x, y, dx, dy, t.h, t.id)
    c.cols.append(k); c.boxes.append((t.id, x, y, 0.0, dx, dy, t.h, t.kg)); c.kg += t.kg
    return k
def put_col(c, k, t, split=False):
    dx, dy = col_orient(c, k, t)
    new = []
    if split and (k.dy - dy > EPS or k.dx - dx > EPS):
        if k.dy - dy > EPS: new.append(Col(k.x, k.y + dy, k.dx, k.dy - dy, k.z, k.top))      # strip beside the box
        if k.dx - dx > EPS: new.append(Col(k.x + dx, k.y, k.dx - dx, dy, k.z, k.top))        # strip behind the box
        c.cols.extend(new)
    c.boxes.append((t.id, k.x, k.y, k.z, dx, dy, t.h, t.kg)); c.kg += t.kg
    k.z += t.h; k.dx, k.dy, k.top = dx, dy, t.id
    return new

def center(c):                                    # move the load as one block toward the center of the base
    cx, cy = c.cg()
    sx = c.L / 2 - cx
    sx = max(-min(b[1] for b in c.boxes), min(sx, min(c.L - (b[1] + b[4]) for b in c.boxes)))
    sy = c.W / 2 - cy
    sy = max(-min(b[2] for b in c.boxes), min(sy, min(band_limit(c, b[3] + b[6]) - (b[2] + b[5]) for b in c.boxes)))
    c.boxes = [(b[0], b[1] + sx, b[2] + sy) + b[3:] for b in c.boxes]
    for k in c.cols: k.x += sx; k.y += sy
    for r in c.rows: r.x += sx; r.ynext += sy

# ----- Algorithm 1 (base heuristic) ---------------------------------------------------------
def fill_column(S, c, k, t, q, L):
    u = t
    while True:
        if q[u.id] == 0 or not fits_on_column(S, c, k, u):
            u = None
            for v in L:
                if q[v.id] > 0 and fits_on_column(S, c, k, v): u = v; break
        if u is None: return
        put_col(c, k, u); q[u.id] -= 1
def fill(S, c, q, L):
    while True:
        opened = False
        for t in L:
            if q[t.id] > 0 and fits_on_floor(S, c, t):
                k = put_floor(c, t); q[t.id] -= 1          # the first box of k stands on the floor
                fill_column(S, c, k, t, q, L)
                opened = True
                break
        if not opened: return
def algorithm1(types, q, contours, P):
    q = dict(q)
    L = sorted((types[t] for t in q), key=lambda b: (b.prio, -b.vol, b.id))
    S = State(contours, P)
    for c in S.contours: fill(S, c, q, L)
    for c in S.contours:
        if c.boxes: center(c)
    return S, q

# ----- Algorithm 2 (heuristic with improvement) ---------------------------------------------------------
@dataclass(frozen=True)
class Rule:
    name: str; order: str = "volume"; split: bool = False
R0, R1, R2 = Rule("r0"), Rule("r1", split=True), Rule("r2", order="area", split=True)
KEY = {"volume": lambda b: (b.prio, -b.vol, b.id), "area": lambda b: (b.prio, -b.l * b.w, -b.h, b.id)}

def fill_ext(S, c, stock, r, types, revisit):
    L = sorted((types[t] for t in stock), key=KEY[r.order])
    Q = list(revisit)
    while True:
        while Q:
            k = Q.pop(0)
            while True:
                top = types.get(k.top)
                seq = ([top] if top in L else []) + [v for v in L if v is not top]
                u = next((v for v in seq if stock[v.id] > 0 and fits_on_column(S, c, k, v)), None)
                if u is None: break
                Q.extend(put_col(c, k, u, r.split)); stock[u.id] -= 1
        t = next((v for v in L if stock[v.id] > 0 and fits_on_floor(S, c, v)), None)
        if t is None: return
        Q.append(put_floor(c, t)); stock[t.id] -= 1

def construct(S, q, a, f_empty, types):
    S2 = S.copy()
    stock = dict(q)
    full = []
    for i, c in enumerate(S2.contours):
        c.nfixed = len(c.boxes)
        fill_ext(S2, c, stock, a[i], types, list(c.cols))
        full.append(any(stock.values()))
    for i, c in enumerate(S2.contours):
        if c.boxes and c.nfixed == 0 and (f_empty or full[i]): center(c)
    loaded = sum((q[t] - stock[t]) * types[t].val for t in q)
    return S2, stock, loaded

def cg_outside(c, tol=0.10):
    cx, cy = c.cg()
    return abs(cx - c.L / 2) > tol * c.L + 1e-6 or abs(cy - c.W / 2) > tol * c.W + 1e-6

def score(Sp, loaded_truck, f, types, counter):
    """Criteria (a) to (e) of BETTER as a tuple compared from left to right."""
    f = {t: n for t, n in f.items() if n > 0}
    if f:
        E, _, loaded_f = construct(Sp, f, [R0] * len(Sp.contours), True, types); counter[0] += 1
        head = (round(loaded_truck, 6), round(loaded_f, 6))
    else:
        E, head = Sp, (round(loaded_truck, 6),)
    used = [c for c in E.contours if c.boxes]
    return head + (-sum(1 for c in used if cg_outside(c)), -len(used), -round(used[-1].volume(), 3) if used else 0.0)

def plan_truck(S, q, f, types, rules=(R0, R1, R2), log=None):
    n = len(S.contours)
    f_empty = not any(v > 0 for v in f.values())
    counter = [0]
    a = [rules[0]] * n
    best, stock, loaded = construct(S, q, a, f_empty, types); counter[0] += 1
    best_score = score(best, loaded, f, types, counter)
    improved = len(rules) > 1
    while improved:
        improved = False
        for N in ("ONE", "TAIL"):
            for i in range(n):
                for r in rules:
                    a2 = a[:i] + [r] + (a[i + 1:] if N == "ONE" else [r] * (n - i - 1))
                    if a2 == a: continue
                    cand, st2, ld2 = construct(S, q, a2, f_empty, types); counter[0] += 1
                    sc = score(cand, ld2, f, types, counter)
                    if sc > best_score:
                        a, best, stock, best_score, improved = a2, cand, st2, sc, True
                        if log is not None: log.append((N, i, r.name))
            if improved: break
    return best, stock, a, counter[0]

def algorithm2(types, M, trucks, contours, P, rules=(R0, R1, R2)):
    S = State(contours, P)
    f = dict(M) if M is not None else {}
    left, moves, constructions = {}, [], 0
    for q in trucks:
        for t, n in q.items():
            if t in f: f[t] = max(0, f[t] - n)
        log = []
        S, stock, a, cnt = plan_truck(S, q, f, types, rules, log)
        constructions += cnt
        moves.append(log)
        for t, n in stock.items():
            if n > 0: left[t] = left.get(t, 0) + n
    return S, left, moves, constructions
