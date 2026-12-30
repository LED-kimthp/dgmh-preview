# 관람 안내 배치도: 벽·문·화장실·계단 도형을 그려 visit.html / en/visit.html 배치도에 끼워 넣음
# 글자·지시선·치수선은 HTML에 손으로 다듬어 둔 것을 그대로 두고 도형 줄만 바꿈 → 다시 돌려도 결과가 같음
# 실행: python -X utf8 tools/build_plan.py
# 근거: 호실 안내판·건물 피난 계획도 현장 사진(2026-12-30 TK 촬영, 원드라이브 12_홈페이지_배치도_현장사진_20261230),
#       시설 배치도 치수(mm). 북쪽이 위(복도·계단실 쪽), 왼쪽이 101호 쪽
import io, math, re

L, D, C = 99505, 9000, 2400          # 건물 길이, 깊이, 복도 깊이
X0, X1 = 38190, 51430                # 가운데 칸(화장실·남북 통로) 좌우 = 103·203호 벽, 104·204호 벽
XM = (X0 + X1) / 2
PJ, BW = 3600, 2000                  # 계단실 돌출 깊이, 가운데 칸 끝에서 계단실까지 들어간 길이
SP, TW = 1400, 4000                  # 화장실 옆 통로 폭, 화장실 폭 (가운데 남는 2,440이 남북 통로)
CRW, CRH = 2200, {1: 2000, 2: 3300}  # 화장실 남쪽 바깥 모서리 칸 폭, 깊이: 1층 장애인 화장실, 2층 작은 칸
S204 = 2200                          # 2층 전시실 앞: 복도로 2m쯤 더 들어가 오른쪽에 두 짝 문 (TK 2026-12-30. 피난 계획도와 다름, 길이는 어림)

# 호실 바닥: (이름, 왼쪽, 오른쪽, 위쪽 벽). 201호는 조각장 | 대고장, 104호는 창호장 1/3 | 소목장 2/3 (TK 확인)
ROOMS = {
    2: [('201a', 0, 5465, 0), ('201b', 5465, 10935, C), ('202', 10935, 21660, C), ('203', 21660, 38190, C), ('204', X1, 88565, 0)],
    1: [('102', 10935, 21660, C), ('103', 21660, 38190, C), ('104a', X1, 56470, C), ('104b', 56470, 66550, C), ('105', 66550, 77880, C), ('106', 77880, 88565, C)],
}
VOID = {2: [(88565, L)], 1: [(0, 10935), (88565, L)]}
HALL = {2: [(5465, X0), (X1, X1 + S204)], 1: [(10935, X0), (X1, 88565)]}     # 복도 바닥. 2층은 201호 가운데까지 (TK 확인), 전시실 쪽은 문 앞까지만
WALLS = {
    2: [(5465, C, X0, C), (5465, 0, 5465, D), (10935, C, 10935, D), (21660, C, 21660, D), (X0, C, X0, D), (X1, C, X1, D), (X1, C, X1 + S204, C), (X1 + S204, 0, X1 + S204, C), (88565, 0, 88565, D)],
    1: [(10935, C, X0, C), (X1, C, 88565, C), (10935, 0, 10935, D), (21660, C, 21660, D), (X0, C, X0, D), (X1, C, X1, D),
        (56470, C, 56470, D), (66550, C, 66550, D), (77880, C, 77880, D), (88565, 0, 88565, D)],
}
# 복도 쪽 문 (피난 계획도): 가운데 칸에 가까운 끝에 외짝문, 먼 끝에 두 짝 문. (벽 x, 문이 뻗는 방향)
SINGLE = {2: [(21660, -1), (X0, -1)], 1: [(21660, -1), (X0, -1), (X1, 1), (66550, 1), (77880, 1)]}
DOUBLE = {2: [(10935, 1), (21660, 1)], 1: [(10935, 1), (21660, 1), (66550, -1), (77880, -1), (88565, -1)]}

TXT = {'ko': ('현관', '남쪽 출입구'), 'en': ('Entrance', 'South entrance')}


class Pen:
    def __init__(s, vertical, scale, ox, oy):
        s.v, s.s, s.ox, s.oy, s.o = vertical, scale, ox, oy, []

    def p(s, x, y):
        a, b = x * s.s, y * s.s
        return (s.ox + b, s.oy + a) if s.v else (s.ox + a, s.oy + b)

    def pts(s, pp):
        return ' '.join('%.1f,%.1f' % s.p(x, y) for x, y in pp)

    def poly(s, pp, cls, close=False):
        s.o.append('<%s class="%s" points="%s"/>' % ('polygon' if close else 'polyline', cls, s.pts(pp)))

    def line(s, x1, y1, x2, y2, cls):
        s.poly([(x1, y1), (x2, y2)], cls)

    def rect(s, x1, y1, x2, y2, cls):
        s.poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], cls, True)

    def raw(s, t):
        s.o.append(t)

    def door(s, hx, hy, d, n, w=1000):
        # hx,hy 경첩, d 벽을 따라가는 방향, n 열리는 쪽
        s.line(hx, hy, hx + d[0] * w, hy + d[1] * w, 'pl-gap')
        s.line(hx, hy, hx + n[0] * w, hy + n[1] * w, 'pl-leaf')
        arc = [(hx + w * (n[0] * math.cos(a) + d[0] * math.sin(a)), hy + w * (n[1] * math.cos(a) + d[1] * math.sin(a))) for a in [i * math.pi / 24 for i in range(13)]]
        s.poly(arc, 'pl-arc')

    def take(s):
        o, s.o = s.o, []
        return o


def room_poly(P, f, no):
    for n, a, b, y0 in ROOMS[f]:
        if n == no == '204':   # 문 앞 복도만큼 모서리가 빠짐
            return '<polygon class="pl-fill" points="%s"/>' % P.pts([(a + S204, 0), (b, 0), (b, D), (a, D), (a, C), (a + S204, C)])
        if n == no:
            return '<polygon class="pl-fill" points="%s"/>' % P.pts([(a, y0), (b, y0), (b, D), (a, D)])
    raise KeyError(no)


def under(P, f, hatch):
    for a, b in VOID[f]:
        P.rect(a, 0, b, D, 'pl-void')
    P.rect(X0 + BW, -PJ, X1 - BW, 0, 'pl-floor')     # 계단실
    P.rect(X0, 0, X1, D, 'pl-floor')                 # 가운데 칸
    for a, b in HALL[f]:
        P.rect(a, 0, b, C, 'pl-floor')
    return [t.replace('class="pl-void"', 'class="pl-void" style="fill:url(#%s)"' % hatch) for t in P.take()]


def over(P, f):
    for w in WALLS[f]:
        P.line(*w, 'pl-in')
    h = CRH[f]
    F = 'style="fill:#5d665f;stroke:none"'
    S2 = 'style="fill:none;stroke:#5d665f;stroke-width:1;stroke-linecap:round;stroke-linejoin:round"'
    for side in (0, 1):                               # 0 왼쪽 여자 화장실(103·203호 쪽), 1 오른쪽 남자 화장실(104·204호 쪽) (안내판)
        k = 1 if side == 0 else -1
        m = (lambda d: X0 + d) if side == 0 else (lambda d: X1 - d)   # 방 쪽 벽에서 잰 거리
        # 화장실 (모서리 칸이 물린 자리는 빠짐)
        P.poly([(m(SP), C), (m(SP + TW), C), (m(SP + TW), D), (m(CRW), D), (m(CRW), D - h), (m(SP), D - h)], 'pl-thin', True)
        P.rect(m(0), D - h, m(CRW), D, 'pl-thin')     # 모서리 칸
        n = 3
        w = (SP + TW - CRW) / n
        for i in range(1, n):
            P.line(m(CRW + i * w), D - 1500, m(CRW + i * w), D, 'pl-hair')
        P.line(m(CRW), D - 1500, m(SP + TW), D - 1500, 'pl-hair')
        px, py = P.p(m(SP + TW / 2), 5000)
        male = side == 1
        body = 'M%.1f,%.1f h3.6 v4 h-1 v3.4 h-1.6 v-3.4 h-1 z' if male else 'M%.1f,%.1f l1.8,-5 l1.8,5 h-1 v2.4 h-1.6 v-2.4 z'
        P.raw('<circle %s cx="%.1f" cy="%.1f" r="1.3"/>' % (F, px, py - 4.4))
        P.raw('<path %s d="%s"/>' % (F, body % (px - 1.8, py - 2.6 if male else py + 2.4)))
        if f == 1:                                    # 장애인 화장실은 1층에만 (안내판). 글자 없이 그림으로만
            wx, wy = P.p(m(CRW / 2), D - h / 2)
            P.raw('<circle %s cx="%.1f" cy="%.1f" r="1.1"/>' % (F, wx - 0.6, wy - 3.9))
            P.raw('<path %s d="M%.1f,%.1f v2.9 h2.6 l1.3,2.6"/>' % (S2, wx - 0.6, wy - 2.2))
            P.raw('<path %s d="M%.1f,%.1f a2.7,2.7 0 1,0 3.6,3.3"/>' % (S2, wx - 2.2, wy - 0.4))
        # 문: 화장실은 옆 통로에서, 모서리 칸은 통로 끝에서
        P.door(m(SP), 3400, (0, 1), (k, 0), 900)
        P.door(m(250), D - h, (k, 0), (0, -1 if f == 1 else 1), 900)
    # 계단: 현관 통로 양옆, 두 줄 계단
    for a, b in ((X0 + BW, X0 + SP + TW), (X1 - SP - TW, X1 - BW)):
        x1, x2, y1, y2 = a + 300, b - 300, -PJ + 300, -300
        P.poly([(x1, y2), (x1, y1), (x2, y1), (x2, y2)], 'pl-thin')
        yl, xm = y1 + 1100, (x1 + x2) / 2
        P.line(xm, yl, xm, y2, 'pl-thin')
        y = yl
        while y < y2 + 1:
            P.line(x1, y, x2, y, 'pl-hair')
            y += 290
    # 바깥벽
    P.poly([(0, 0), (X0 + BW, 0), (X0 + BW, -PJ), (X1 - BW, -PJ), (X1 - BW, 0), (L, 0), (L, D), (0, D)], 'pl-out', True)
    # 방 문
    for x, k in SINGLE[f]:
        P.door(x + k * 300, C, (k, 0), (0, 1))
    for x, k in DOUBLE[f]:
        P.door(x + k * 300, C, (k, 0), (0, 1), 900)
        P.door(x + k * 2100, C, (-k, 0), (0, 1), 900)
    if f == 2:
        P.door(5465, 600, (0, 1), (-1, 0))            # 조각장: 복도 끝 정면 (TK 확인)
        P.door(10935 - 500, C, (-1, 0), (0, 1))       # 대고장: 202호 쪽 옆벽 (TK 확인)
        P.door(X1 + 200, C, (1, 0), (0, 1), 900)      # 전시실: 복도 오른편 두 짝 문 (TK 2026-12-30)
        P.door(X1 + S204 - 200, C, (-1, 0), (0, 1), 900)
        P.door(XM - 450, D, (1, 0), (0, -1), 900)     # 남쪽 문
    else:
        P.door(XM - 950, -PJ, (1, 0), (0, 1), 950)    # 현관
        P.door(XM + 950, -PJ, (-1, 0), (0, 1), 950)
        P.door(XM - 900, D, (1, 0), (0, -1), 900)     # 남쪽 출입구
        P.door(XM + 900, D, (-1, 0), (0, -1), 900)
    return P.take()


def marks(P, lang, vertical):
    n, s = TXT[lang]
    ex, ey = P.p(XM, -PJ)
    sx, sy = P.p(XM, D)
    if not vertical:
        return ['<path class="pl-ent" d="M%.1f %.1f l-5 -8 h10z"/>' % (ex, ey - 4),
                '<text class="pl-entt" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (ex, ey - 17, n),
                '<path class="pl-ent" d="M%.1f %.1f l-5 8 h10z"/>' % (sx, sy + 3.5),
                '<text class="pl-entt" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (sx, sy + 22, s)]   # 방 이름과 같은 줄
    o = ['<path class="pl-ent" d="M%.1f %.1f l-8 -5 v10z"/>' % (ex - 4, ey)]
    if lang == 'ko':
        o.append('<text class="pl-entt" x="%.1f" y="%.1f">%s</text>' % (ex - 24.3, ey - 12, n))
    else:   # 영문은 길어서 세로로
        o.append('<text class="pl-entt" transform="rotate(-90 %.1f %.1f)" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (ex - 15.8, ey, ex - 15.8, ey, n))
    o.append('<path class="pl-ent" d="M%.1f %.1f l8 -5 v10z"/>' % (sx + 4, sy))
    o.append('<text class="pl-entt" x="%.1f" y="%.1f">%s</text>' % (sx + 15.5, sy + 4, s))
    return o


GEO = re.compile(r'<(?:polygon|polyline) class="pl-(?:void|floor|in|thin|hair|gap|leaf|arc|out)"|<(?:circle|path) style="fill:(?:#5d665f|none;stroke:#5d665f)|<(?:path|text) class="pl-entt?"')


def redraw(svg, lang):
    lines = svg.split('\n')
    vertical = 'plan-v' in lines[0]
    hatch = re.search(r'<pattern id="([^"]+)"', svg).group(1)
    if vertical:
        pens = dict.fromkeys((1, 2), Pen(True, 640 / L, 44, 38))
    else:
        pens = {2: Pen(False, 1000 / L, 20, 96), 1: Pen(False, 1000 / L, 20, 282)}
    out, cur, pending, depth, room = [], None, False, 0, None

    def flush():
        o = over(pens[cur], cur)
        return o + (marks(pens[cur], lang, vertical) if cur == 1 else [])

    for t in lines:
        if depth:
            if t == '</g>':
                depth, room = 0, None
            elif room and t.startswith('<polygon class="pl-fill"'):
                t = room_poly(pens[cur], cur, room)
            out.append(t)
            continue
        m = re.match(r'<g class="pl-room" data-room="([^"]+)"', t)
        if m:
            f = int(m.group(1)[0])
            if f != cur:
                if pending:
                    out += flush()
                cur, pending = f, True
                out += under(pens[cur], cur, hatch)
            depth, room = 1, m.group(1)
            out.append(t)
            continue
        if t.startswith('<g class="pl-lab"'):
            depth = 1
            out.append(t)
            continue
        if GEO.match(t):
            continue
        if pending and not t.startswith('<defs'):
            out += flush()
            pending = False
        out.append(t)
    return '\n'.join(out)


if __name__ == '__main__':
    for f, lang in (('visit.html', 'ko'), ('en/visit.html', 'en')):
        s = io.open(f, encoding='utf-8', newline='').read()
        s2, n = re.subn(r'<svg class="plan plan-[hv]".*?</svg>', lambda m: redraw(m.group(0), lang), s, flags=re.S)
        print(f, n, len(s), '->', len(s2))
        io.open(f, 'w', encoding='utf-8', newline='').write(s2)
