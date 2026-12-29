# 관람 안내 배치도: 시설 배치도 도면(치수 mm)으로 평면도 SVG를 그려 visit.html / en/visit.html에 넣음
# 실행: python -X utf8 tools/build_plan.py
import io, math, re

L, D, C, PJ = 99505, 9000, 2400, 2600          # 건물 길이, 깊이, 복도 깊이, 계단실 돌출
X0, X1 = 38190, 51430                           # 계단실 좌우
XS = [0, 10935, 21660, 38190, 51430, 66550, 77880, 88565, 99505]
DIMS = [(0, 10935), (10935, 21660), (21660, 38190), (51430, 88565), (88565, 99505)]
M2 = {'201': 98.2, '202': 70.9, '203': 109.3, '204': 325.0, '102': 70.9, '103': 109.4, '104': 98.0, '105': 73.4, '106': 69.3}

F2 = [('201', 0, 10935, True), ('202', 10935, 21660, False), ('203', 21660, 38190, False), ('204', 51430, 88565, True)]
F1 = [('102', 10935, 21660, False), ('103', 21660, 38190, False), ('104', 51430, 66550, False), ('105', 66550, 77880, False), ('106', 77880, 88565, False)]
VOID2 = [(88565, 99505)]
DOOR204 = 1250   # 204호 문은 복도 끝부분 오른편에 붙음. 문으로 들어서면 오른쪽은 바로 벽 (TK 확인)
SPLIT = {'104': 1 / 3}   # 방 안 칸막이 위치(왼쪽부터 비율): 104호 창호장 1/3, 소목장 2/3, 문 따로 (TK 확인)
NOTCH = {'201': 5470, '204': 3800}   # 복도가 방 앞으로 들어온 길이(mm): 201호는 방 가운데까지, 204호는 화장실을 지나 문 앞까지 (TK 확인)
VOID1 = [(0, 10935), (88565, 99505)]

KO = dict(lang='ko', t={'202': '예능1실', '203': '예능2실'}, f1='1층 평면도', f2='2층 평면도', hall='복도', door='현관', wc='화장실', wca='장애인 화장실', unit='단위 mm', room='%s호', up='올라감', dn='내려감',
          label='대구광역시 무형유산 전수교육관 %s. 호실: %s',
          n={'201': ['조각장', '대고장'], '202': ['판소리 심청가', '동부민요', '영제시조', '가곡'], '203': ['판소리 흥보가', '살풀이춤', '수건춤'], '204': ['전시실'],
             '102': ['사무실'], '103': ['기획전시 공연실'], '104': ['창호장', '소목장'], '105': ['모필장'], '106': ['단청장']})
EN = dict(lang='en', t={'202': 'Performing Arts Room 1', '203': 'Performing Arts Room 2'}, f1='1st floor plan', f2='2nd floor plan', hall='Corridor', door='Entrance', wc='WC', wca='Accessible WC', unit='Unit: mm', room='Room %s', up='UP', dn='DN',
          label='Daegu Intangible Cultural Heritage Training Center, %s. Rooms: %s',
          n={'201': ['Jogakjang', 'Daegojang'], '202': ['Pansori Simcheongga', 'Dongbu Minyo', 'Yeongje Sijo', 'Gagok'], '203': ['Pansori Heungboga', 'Salpurichum', 'Sugeonchum'], '204': ['Exhibition Room'],
             '102': ['Office'], '103': ['Exhibition and Performance Room'], '104': ['Changhojang', 'Somokjang'], '105': ['Mopiljang'], '106': ['Dancheongjang']})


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

    def text(s, x, y, t, cls, dx=0, dy=0, anchor=None):
        px, py = s.p(x, y)
        s.o.append('<text class="%s" x="%.1f" y="%.1f"%s>%s</text>' % (cls, px + dx, py + dy, ' text-anchor="%s"' % anchor if anchor else '', t))

    def door(s, hx, hy, d, n, w=1000):
        # hx,hy 경첩, d 벽을 따라가는 방향, n 열리는 쪽
        s.line(hx, hy, hx + d[0] * w, hy + d[1] * w, 'pl-gap')
        s.line(hx, hy, hx + n[0] * w, hy + n[1] * w, 'pl-leaf')
        arc = [(hx + w * (n[0] * math.cos(a) + d[0] * math.sin(a)), hy + w * (n[1] * math.cos(a) + d[1] * math.sin(a))) for a in [i * math.pi / 24 for i in range(13)]]
        s.poly(arc, 'pl-arc')


def floor(pen, rooms, voids, T, first, lay):
    P = pen
    # 바닥
    for no, a, b, full in rooms:
        pass
    for a, b in voids:
        P.rect(a, 0, b, D, 'pl-void')
    # 계단실 바닥
    P.poly([(X0, -PJ), (X1, -PJ), (X1, D), (X0, D)], 'pl-floor', True)
    hall = [(XS[1], XS[3])] + ([(XS[4], XS[7])] if first else [])
    if not first:
        hall = [(XS[1] - NOTCH['201'], XS[3]), (XS[4], XS[4] + NOTCH['204'])]
    for a, b in hall:
        P.rect(a, 0, b, C, 'pl-floor')
    # 호실 (바닥 + 번호 + 이름)
    for no, a, b, full in rooms:
        y0 = 0 if full else C
        cx, cy = (a + b) / 2, (y0 + D) / 2
        names = T['n'][no]
        P.raw('<g class="pl-room" data-room="%s" tabindex="0" role="img" aria-label="%s %s">' % (no, T['room'] % no, ', '.join(names)))
        nt = NOTCH.get(no, 0)
        if nt and b <= X0:
            cx = (a + b - nt) / 2
            P.poly([(a, 0), (b - nt, 0), (b - nt, C), (b, C), (b, D), (a, D)], 'pl-fill', True)
        elif nt:
            xw = a + nt - DOOR204
            P.poly([(a + nt, 0), (b, 0), (b, D), (xw, D), (xw, C), (a + nt, C)], 'pl-fill', True)
        else:
            P.rect(a, y0, b, D, 'pl-fill')
        lay(P, no, a + (nt if nt and b > X0 else 0), b, y0, cx, cy, names, T)
        P.raw('</g>')
    # 벽: 안쪽 칸막이
    inner = []
    for no, a, b, full in rooms:
        nt = NOTCH.get(no, 0)
        if not full:
            inner.append((a, C, b, C))
        elif nt and b <= X0:
            inner += [(b - nt, C, b, C), (b - nt, 0, b - nt, D)]
        elif nt:
            inner += [(a, C, a + nt, C), (a + nt, 0, a + nt, C), (a + nt - DOOR204, C, a + nt - DOOR204, D)]
    xs = sorted({a for _, a, b, _ in rooms} | {b for _, a, b, _ in rooms} | {v for ab in voids for v in ab})
    fullx = {a for _, a, b, f in rooms if f} | {b for _, a, b, f in rooms if f} | {v for ab in voids for v in ab}
    for x in xs:
        if x in (0, L):
            continue
        if x == X1 and not first:
            continue   # 2층: 계단실 오른쪽 벽 대신 합친 화장실 끝 벽(xw)이 경계
        if x in (X0, X1):
            # 계단실 벽: 복도와 만나는 쪽은 열림
            open_side = any(a <= x <= b for a, b in hall)
            inner.append((x, C if open_side else 0, x, D))
        else:
            notched = any(NOTCH.get(no) and x == (b if b <= X0 else a) for no, a, b, f in rooms)
            inner.append((x, C if notched or x not in fullx else 0, x, D))
    for x1, y1, x2, y2 in inner:
        P.line(x1, y1, x2, y2, 'pl-in')
    # 화장실
    xr = X1 if first else X1 + NOTCH['204'] - DOOR204   # 2층 남자 화장실은 전시실 벽까지 (TK: 빈 칸은 합침)
    for a, b in ((X0, X0 + 5200), (X1 - 5200, xr)):
        P.rect(a, 3300, b, D, 'pl-thin')
        for i in range(1, 4):
            P.line(a + i * 1150, D - 1700, a + i * 1150, D, 'pl-hair')
        P.line(a, D - 1700, a + 3450, D - 1700, 'pl-hair')
        px, py = P.p((a + b) / 2, 5000)
        F = 'style="fill:#5d665f;stroke:none"'
        male = a > X0   # 전시실 쪽(오른쪽) 남자, 201호 쪽(왼쪽) 여자 (TK 확인)
        body = 'M%.1f,%.1f h3.6 v4 h-1 v3.4 h-1.6 v-3.4 h-1 z' if male else 'M%.1f,%.1f l1.8,-5 l1.8,5 h-1 v2.4 h-1.6 v-2.4 z'
        P.raw('<circle %s cx="%.1f" cy="%.1f" r="1.3"/>' % (F, px, py - 4.4))
        P.raw('<path %s d="%s"/>' % (F, body % (px - 1.8, py - 2.6 if male else py + 2.4)))
        if first:   # 장애인 화장실은 1층에만, 남·여 한 칸씩 (TK 확인). 글자 없이 그림으로만
            P.rect(a + 3450, D - 2400, b, D, 'pl-hair')
            wx, wy = P.p((a + 3450 + b) / 2, D - 1200)
            S2 = 'style="fill:none;stroke:#5d665f;stroke-width:1;stroke-linecap:round;stroke-linejoin:round"'
            P.raw('<circle %s cx="%.1f" cy="%.1f" r="1.1"/>' % (F, wx - 0.6, wy - 3.9))
            P.raw('<path %s d="M%.1f,%.1f v2.9 h2.6 l1.3,2.6"/>' % (S2, wx - 0.6, wy - 2.2))
            P.raw('<path %s d="M%.1f,%.1f a2.7,2.7 0 1,0 3.6,3.3"/>' % (S2, wx - 2.2, wy - 0.4))
    # 계단
    for a, b, rev in ((X0 + 500, X0 + 5000, False), (X1 - 5000, X1 - 500, True)):
        P.rect(a, -PJ + 450, b, -350, 'pl-thin')
        x = a + 300
        while x < b - 100:
            P.line(x, -PJ + 450, x, -350, 'pl-hair')
            x += 300
        ym = (-PJ + 450 - 350) / 2
        s, e = (b - 350, a + 500) if rev else (a + 350, b - 500)
        P.line(s, ym, e, ym, 'pl-thin')
        k = -1 if rev else 1
        P.poly([(e - k * 380, ym - 260), (e, ym), (e - k * 380, ym + 260)], 'pl-thin')
    # 화장실 문 (계단 양옆, 1·2층 모두)
    P.door(X0 + 1500, 3300, (1, 0), (0, 1), 900)
    P.door(X1 - 1500, 3300, (-1, 0), (0, 1), 900)
    # 바깥벽
    P.poly([(0, 0), (X0, 0), (X0, -PJ), (X1, -PJ), (X1, 0), (L, 0), (L, D), (0, D)], 'pl-out', True)
    # 문
    for no, a, b, full in rooms:
        if not full:
            near = b if b <= X0 else a          # 계단실에 가까운 쪽
            k = -1 if b <= X0 else 1
            P.door(near + k * 900, C, (k, 0), (0, 1))
            if SPLIT.get(no):
                xs = a + (b - a) * SPLIT[no]
                P.line(xs, C, xs, D, 'pl-in')
                P.door(xs + k * 900, C, (k, 0), (0, 1))
        elif b <= X0:
            P.door(b - NOTCH.get(no, 0), 600, (0, 1), (-1, 0))
            if NOTCH.get(no):   # 201호: 복도 끝 정면 문(조각장)과 202호 쪽 옆벽 문
                P.door(b - 500, C, (-1, 0), (0, 1))
        elif NOTCH.get(no):   # 204호 전시실: 복도를 가다가 오른편 옆벽에 문
            P.door(a + NOTCH[no] - DOOR204 + 150, C, (1, 0), (0, 1))
        else:
            P.door(a, 600, (0, 1), (1, 0))
    if first:
        xm = (X0 + X1) / 2
        P.door(xm - 950, -PJ, (1, 0), (0, 1), 950)
        P.door(xm + 950, -PJ, (-1, 0), (0, 1), 950)


def dims(P, y):
    for a, b in DIMS:
        P.line(a, y, b, y, 'pl-dim')
        for x in (a, b):
            P.line(x - 260, y + 260, x + 260, y - 260, 'pl-dim')
            P.line(x, y - 700, x, y + 350, 'pl-dim')
        P.text((a + b) / 2, y, '{:,}'.format(b - a), 'pl-dimt', dy=-5, anchor='middle')


def svg_h(T):
    S = 1000 / L
    W, H = 1040, 442
    out = ['<svg class="plan plan-h" viewBox="0 0 %d %d" role="group" aria-label="%s">' % (W, H, T['label'] % (T['f2'] + ', ' + T['f1'], '201~204, 102~106' if T['lang'] == 'ko' else '201–204, 102–106'))]
    out.append('<defs><pattern id="pl-hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" class="pl-hatchl"/></pattern></defs>')

    def lay_up(P, no, a, b, y0, cx, cy, names, T):
        tt = T['t'].get(no)
        names = ([tt] if tt else []) + names
        lx, ly = P.p(a, y0)
        lx += 32 if no == '203' else 15   # 202호 영문 이름이 길어 203호 지시선을 조금 오른쪽으로
        P.raw('<circle class="pl-dot" cx="%.1f" cy="%.1f" r="1.8"/>' % (lx, ly + 11))
        P.raw('<line class="pl-lead" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (lx, ly + 11, lx, P.oy - 13 - (len(names) - 1) * 13.5 - 9))
        for i, n in enumerate(names):
            P.raw('<text class="pl-name%s" x="%.1f" y="%.1f">%s</text>' % (' pl-rn' if tt and i == 0 else '', lx + 7, P.oy - 13 - (len(names) - 1 - i) * 13.5, n))
        P.text(cx, cy, no, 'pl-no', dy=3, anchor='middle')
        P.text(cx, cy, '%.1f㎡' % M2[no], 'pl-area', dy=16, anchor='middle')

    def lay_dn(P, no, a, b, y0, cx, cy, names, T):
        if SPLIT.get(no):   # 왼쪽 칸 이름은 둘째 줄, 오른쪽 칸은 첫째 줄 (지시선이 글자를 지나지 않게)
            xs = a + (b - a) * SPLIT[no]
            for x0, n, row in ((a, names[0], 1), (xs, names[1], 0)):
                lx, ly = P.p(x0, D)
                lx += 15
                P.raw('<circle class="pl-dot" cx="%.1f" cy="%.1f" r="1.8"/>' % (lx, ly - 11))
                P.raw('<line class="pl-lead" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (lx, ly - 11, lx, ly + 21 + row * 13.5))
                P.raw('<text class="pl-name" x="%.1f" y="%.1f">%s</text>' % (lx + 7, ly + 22 + row * 13.5, n))
            P.text(cx, cy, no, 'pl-no', dy=3, anchor='middle')
            P.text(cx, cy, '%.1f㎡' % M2[no], 'pl-area', dy=16, anchor='middle')
            return
        lx, ly = P.p(a, D)
        lx += 15
        P.raw('<circle class="pl-dot" cx="%.1f" cy="%.1f" r="1.8"/>' % (lx, ly - 11))
        P.raw('<line class="pl-lead" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (lx, ly - 11, lx, ly + 18 + (len(names) - 1) * 13.5 + 3))
        for i, n in enumerate(names):
            P.raw('<text class="pl-name" x="%.1f" y="%.1f">%s</text>' % (lx + 7, ly + 22 + i * 13.5, n))
        P.text(cx, cy, no, 'pl-no', dy=3, anchor='middle')
        P.text(cx, cy, '%.1f㎡' % M2[no], 'pl-area', dy=16, anchor='middle')

    p2 = Pen(False, S, 20, 96)
    floor(p2, F2, VOID2, T, False, lay_up)
    p2.text((XS[1] + XS[3]) / 2, C / 2, T['hall'], 'pl-hall', dy=3, anchor='middle')
    p2.text(XS[4] + NOTCH['204'] / 2, C / 2, T['hall'], 'pl-hall', dy=3, anchor='middle')
    dims(p2, D + 2400)
    p2.text(L, D + 2400, T['unit'], 'pl-note', dy=14, anchor='end')
    p2.text(L, -PJ, T['f2'], 'pl-title', dy=-22, anchor='end')
    p1 = Pen(False, S, 20, 282)
    floor(p1, F1, VOID1, T, True, lay_dn)
    for a, b in ((XS[1], XS[3]), (XS[4], XS[7])):
        p1.text((a + b) / 2, C / 2, T['hall'], 'pl-hall', dy=3, anchor='middle')
    xm = (X0 + X1) / 2
    ex, ey = p1.p(xm, -PJ)
    p1.raw('<path class="pl-ent" d="M%.1f %.1f l-5 -8 h10z"/>' % (ex, ey - 4))
    p1.raw('<text class="pl-entt" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (ex, ey - 17, T['door']))
    p1.text(L, D, T['f1'], 'pl-title', dy=44, anchor='end')
    # 축척 막대
    bx, by = 20, H - 16
    bar = ['<g class="pl-scale">']
    for i, m in enumerate((0, 5, 10, 20)):
        x = bx + m * 1000 * S
        bar.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d"/><text x="%.1f" y="%d" text-anchor="middle">%s</text>' % (x, by - 4, x, by, x, by - 8, ('%dm' % m) if m == 20 else m))
    bar.append('<line x1="%d" y1="%d" x2="%.1f" y2="%d"/><rect x="%d" y="%d" width="%.1f" height="3"/><rect x="%.1f" y="%d" width="%.1f" height="3"/></g>' % (bx, by, bx + 20000 * S, by, bx, by - 3, 5000 * S, bx + 10000 * S, by - 3, 10000 * S))
    return '\n'.join(out + p2.o + p1.o + bar + ['</svg>']).replace('class="pl-void"', 'class="pl-void" style="fill:url(#pl-hatch)"')


def svg_v(T, first):
    S = 640 / L
    W, H = 340, 700
    rooms, voids = (F1, VOID1) if first else (F2, VOID2)
    title = T['f1'] if first else T['f2']
    out = ['<svg class="plan plan-v" viewBox="0 0 %d %d" role="group" aria-label="%s">' % (W, H, T['label'] % (title, ', '.join(r[0] for r in rooms)))]
    out.append('<defs><pattern id="pl-hatch-v%d" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" class="pl-hatchl"/></pattern></defs>' % first)

    def lay(P, no, a, b, y0, cx, cy, names, T):
        if SPLIT.get(no):   # 칸마다 지시선, 이름은 각 칸 높이에
            xs = a + (b - a) * SPLIT[no]
            ys = []
            for (p0, p1), n in zip(((a, xs), (xs, b)), names):
                px, py = P.p((p0 + p1) / 2, D)
                P.raw('<circle class="pl-dot" cx="%.1f" cy="%.1f" r="1.8"/>' % (px - 8, py))
                P.raw('<line class="pl-lead" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (px - 8, py, px + 16, py))
                P.raw('<text class="pl-name" x="%.1f" y="%.1f">%s</text>' % (px + 22, py + 4, n))
                ys.append(py)
            P.raw('<text class="pl-vno" x="%.1f" y="%.1f">%s<tspan class="pl-area" dx="7">%.1f㎡</tspan></text>' % (px + 22, ys[0] - 13, T['room'] % no, M2[no]))
            P.text(cx, cy, no, 'pl-no', dx=-2, dy=5, anchor='middle')
            return
        px, py = P.p(cx, D)
        P.raw('<circle class="pl-dot" cx="%.1f" cy="%.1f" r="1.8"/>' % (px - 8, py))
        P.raw('<line class="pl-lead" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (px - 8, py, px + 16, py))
        n = len(names) + 1
        top = py - (n * 15.5) / 2 + 12
        tt = T['t'].get(no)
        P.raw('<text class="pl-vno" x="%.1f" y="%.1f">%s<tspan class="pl-area" dx="7">%.1f㎡</tspan></text>' % (px + 22, top, (T['room'] % no) + (' ' + tt if tt else ''), M2[no]))
        for i, nm in enumerate(names):
            P.raw('<text class="pl-name" x="%.1f" y="%.1f">%s</text>' % (px + 22, top + (i + 1) * 15.5, nm))
        P.text(cx, cy, no, 'pl-no', dx=-2, dy=5, anchor='middle')

    P = Pen(True, S, 44, 38)
    floor(P, rooms, voids, T, first, lay)
    P.raw('<text class="pl-title" text-anchor="end" x="%d" y="22">%s</text>' % (W - 6, title))
    if first:
        ex, ey = P.p((X0 + X1) / 2, -PJ)
        P.raw('<path class="pl-ent" d="M%.1f %.1f l-8 -5 v10z"/>' % (ex - 4, ey))
        P.raw('<text class="pl-entt" x="%.1f" y="%.1f">%s</text>' % (3, ey - 12, T['door']))
    return ('\n'.join(out + P.o + ['</svg>'])).replace('class="pl-void"', 'class="pl-void" style="fill:url(#pl-hatch-v%d)"' % first)


def build(T):
    h = svg_h(T)
    v2, v1 = svg_v(T, False), svg_v(T, True)
    return '<div class="floors">\n<div class="plan-paper">\n%s\n%s\n%s\n</div>\n      </div>' % (h, v2, v1)


if __name__ == '__main__':
    for f, T in (('visit.html', KO), ('en/visit.html', EN)):
        s = io.open(f, encoding='utf-8', newline='').read()
        s2, n = re.subn(r'<div class="floors">.*?\n      </div>', lambda m: build(T), s, count=1, flags=re.S)
        print(f, n)
        io.open(f, 'w', encoding='utf-8', newline='').write(s2)
