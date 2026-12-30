# -*- coding: utf-8 -*-
"""교육 시간표와 종목 쪽을 한 자료에서 만든다.

  python tools/edu_source.py    data/edu.json 을 다시 씀 (팜플렛을 옮겨 적은 원자료)
  python tools/build_edu.py     아래를 다시 만듦 (여러 번 돌려도 같은 결과)
    - assets/edu-data.js                      달력·수업일 계산에 쓰는 자료
    - learn.html                              <!-- EDU:TT --> 사이: 교육 시간표, 종목별 교육
    - heritage/gosan-nongak.html              <!-- EDU:LEARN --> 사이: 교육·신청
    - heritage/<slug>.html (고산농악 밖 19종목) data/heritage/<slug>.json 이 있는 종목만

달을 바꿀 일은 없다. 화면이 열린 날의 달을 스스로 계산한다(자료의 first~last 범위 안).
해가 바뀌어 시간표가 새로 나오면 tools/edu_source.py 의 수업과 first/last/closed 를 고친다."""
import datetime, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = "1230c"                       # style.css, edu.js 판 번호
DAYS = "월화수목금토일"
DAYL = ["월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일"]
NTH = {1: "첫째", 2: "둘째", 3: "셋째", 4: "넷째", 5: "다섯째"}


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf-8", newline="") as f:
        return f.read()


def wr(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    old = rd(p) if os.path.exists(full) else None
    if old != s:
        with open(full, "w", encoding="utf-8", newline="") as f:
            f.write(s)
    return old != s


D = json.loads(rd("data/edu.json"))
PROG = {p["slug"]: p for p in D["programs"]}
FY, FM = map(int, D["first"].split("-"))
e = lambda s: html.escape(str(s), quote=True)


def dur(m):
    if not m:
        return ""
    if m % 60 == 0:
        return f"{m // 60}시간"
    return f"{m}분"


def room(r, long=False):
    return f'{D["rooms"][r]} {r}호' if long else f"{r}호"


def tel(t):
    return "tel:" + re.sub(r"\D", "", t)


def month_dates(day, nth=0, y=FY, m=FM):
    """그 달에 수업이 열리는 날, 휴관으로 빠지는 날"""
    op, shut = [], []
    d = datetime.date(y, m, 1)
    while d.month == m:
        if d.isoweekday() == day and (not nth or (d.day + 6) // 7 == nth):
            (shut if d.isoformat() in D["closed"] else op).append(d.day)
        d += datetime.timedelta(days=1)
    return op, shut


def dates_html(day, nth=0):
    op, shut = month_dates(day, nth)
    h = f"{FM}월 <b>{'·'.join(map(str, op))}일</b>" if op else f"{FM}월 <b>수업 없음</b>"
    if shut:
        h += f" <small>{'·'.join(map(str, shut))}일 휴관</small>"
    return h


def sessions(p):
    """(반, 수업) 을 요일·시각 순으로"""
    out = [(c, s) for c in p["classes"] for s in c["sessions"]]
    return sorted(out, key=lambda cs: (cs[1]["day"], cs[1]["start"]))


def fee_badge(fee):
    if fee == "무료":
        return '<span class="fee free">무료</span>'
    if fee == "유료":
        return '<span class="fee">유료</span>'
    return ""


# ------------------------------------------------------------------ 자료 (JS)
def build_data_js():
    items = [dict(s=p["slug"], n=p["name"], k=p["kind"]) for p in D["programs"] if p["classes"]]
    js = "window.EDU=" + json.dumps(dict(first=D["first"], last=D["last"], closed=D["closed"], items=items),
                                    ensure_ascii=False, separators=(",", ":")) + ";\n"
    return wr("assets/edu-data.js", js)


# ------------------------------------------------------------------ 배우기·체험
def tt_row(p, c, s, pre=""):
    nth = f' data-nth="{s["nth"]}"' if s.get("nth") else ""
    free = "1" if c["fee"] == "무료" else "0"
    note = f'<small class="tt-nth">매월 {NTH[s["nth"]]} 주</small>' if s.get("nth") else ""
    d = dur(s["min"])
    return (f'<li class="tt-row" data-s="{p["slug"]}" data-free="{free}"{nth}>'
            f'<a href="{pre}heritage/{p["slug"]}.html#learn">'
            f'<span class="tt-t"><b>{s["start"]}</b>{f"<small>{d}</small>" if d else ""}</span>'
            f'<span class="tt-n"><b>{e(p["name"])}</b><small>{e(c["level"])}</small>{note}</span>'
            f'<span class="tt-m">{e(s["role"])} {e(s["teacher"])}<small>{room(s["room"])}</small></span>'
            f'<span class="tt-f">{fee_badge(c["fee"])}</span>'
            f'</a></li>')


def build_tt(pre=""):
    by = {d: [] for d in range(1, 8)}
    for p in D["programs"]:
        for c, s in sessions(p):
            by[s["day"]].append((s["start"], p, c, s))
    panels = []
    for d in range(1, 8):
        rows = "\n            ".join(tt_row(p, c, s, pre) for _, p, c, s in sorted(by[d], key=lambda x: (x[0], x[1]["name"])))
        panels.append(f'''        <div class="tt-wd" data-wd="{d}">
          <h3 class="tt-wd-h">{DAYL[d - 1]}</h3>
          <ol class="tt-list">
            {rows}
          </ol>
        </div>''')
    opts = "".join(f'<option value="{p["slug"]}">{e(p["name"])}</option>' for p in D["programs"] if p["classes"])
    n_ses = sum(len(v) for v in by.values())
    n_item = sum(1 for p in D["programs"] if p["classes"])
    return f'''  <section class="section tt" id="timetable" aria-labelledby="tt-h">
    <div class="wrap">
      <div class="tt-hd">
        <h2 id="tt-h">교육 시간표</h2>
        <p class="tt-basis">{n_item}종목 주 {n_ses}회 · 2026 교육 프로그램 기준 · <a href="{pre}board/eduschedule/1350.html">팜플렛 원본</a></p>
      </div>
      <div class="tt-box" data-tt>
        <div class="tt-side">
          <div class="tt-cal" data-tt-cal hidden></div>
          <div class="tt-tools" data-tt-tools hidden>
            <label class="tt-sel"><span>종목</span><select data-tt-item><option value="">전체 종목</option>{opts}</select></label>
            <label class="tt-chk"><input type="checkbox" data-tt-free><span>무료 수업</span></label>
          </div>
        </div>
        <div class="tt-main">
          <h3 class="tt-date" data-tt-date hidden></h3>
          <p class="tt-sub" data-tt-sub hidden></p>
          <p class="tt-msg" data-tt-msg hidden></p>
{chr(10).join(panels)}
        </div>
      </div>
    </div>
  </section>
'''


def build_matrix(pre=""):
    body = []
    for k in ("gi", "yg", "yi"):
        ps = [p for p in D["programs"] if p["kind"] == k and p["classes"]]
        body.append(f'          <tr class="em-k"><th colspan="8" scope="colgroup">{D["kinds"][k]} <span>{len(ps)}</span></th></tr>')
        for p in ps:
            cells = []
            for d in range(1, 8):
                chips = []
                for c, s in sessions(p):
                    if s["day"] != d:
                        continue
                    lab = c["level"] + (f' · {c["fee"]}' if c["fee"] else "") + (f' · 매월 {NTH[s["nth"]]} 주' if s.get("nth") else "")
                    cls = "ec free" if c["fee"] == "무료" else "ec"
                    nth = f'<small>{NTH[s["nth"]]} 주</small>' if s.get("nth") else ""
                    chips.append(f'<span class="{cls}" title="{e(lab)}">{nth}{s["start"]}<span class="sr-only"> {e(lab)}</span></span>')
                cells.append(f'<td data-d="{DAYS[d - 1]}">{"".join(chips)}</td>' if chips else "<td></td>")
            who = " · ".join(f'{c["role"]} {c["name"]}' for c in p["contacts"][:1])
            img = card_img(p["slug"], pre)
            body.append(f'          <tr><th scope="row"><a href="{pre}heritage/{p["slug"]}.html#learn">{img}<b>{e(p["name"])}</b><small>{e(who)}</small></a></th>{"".join(cells)}</tr>')
    head = "".join(f'<th scope="col">{d}</th>' for d in DAYS)
    return f'''  <section class="section" aria-labelledby="list-h">
    <div class="wrap">
      <div class="tt-hd">
        <h2 id="list-h">종목별 교육</h2>
        <p class="em-legend"><span class="ec free">10:00</span>수강료 무료<span class="ec">10:00</span>유료·문의<i>시작 시각 기준</i></p>
      </div>
      <table class="em">
        <caption class="sr-only">종목별 정규 교육 요일과 시작 시각</caption>
        <thead><tr><th scope="col">종목</th>{head}</tr></thead>
        <tbody>
{chr(10).join(body)}
        </tbody>
      </table>
    </div>
  </section>
'''


CUT = None


def card_img(slug, pre=""):
    """첫 화면 종목 카드에 쓰는 보유자 사진(같은 파일)"""
    global CUT
    if CUT is None:
        CUT = dict(re.findall(r'<img src="(assets/img/her(?:-cut)?/([a-z0-9-]+?)(?:-1)?\.(?:webp|jpg)(?:\?v=\d+)?)"', rd("index.html")))
        CUT = {v: k for k, v in CUT.items()}
    src = CUT.get(slug)
    return f'<img class="em-ph" src="{pre}{src}" alt="" width="360" height="360" loading="lazy">' if src else ""


# ------------------------------------------------------------------ 종목 쪽: 교육·신청
def build_learn(p, pre="../", extra=None):
    extra = extra or {}
    blocks = []
    for c in p["classes"]:
        ses = []
        for s in sorted(c["sessions"], key=lambda s: (s["day"], s["start"])):
            d = dur(s["min"])
            nth = f'매월 {NTH[s["nth"]]} 주 ' if s.get("nth") else "매주 "
            key = f'{s["day"]},{s["nth"]}' if s.get("nth") else str(s["day"])
            ses.append(
                f'<li><span class="cl-day"><b>{DAYS[s["day"] - 1]}</b></span>'
                f'<span class="cl-time"><small>{nth}{DAYL[s["day"] - 1]}</small><b>{s["start"]}</b>{f"<i>{d}</i>" if d else ""}</span>'
                f'<span class="cl-who">{e(s["role"])} {e(s["teacher"])}<small>{room(s["room"], True)}</small></span>'
                f'<span class="cl-dates" data-edu-dates="{key}">{dates_html(s["day"], s.get("nth", 0))}</span></li>')
        meta = " · ".join(x for x in (c["target"], c["content"]) if x)
        blocks.append(f'''        <article class="cl">
          <header class="cl-hd"><h3>{e(c["level"])}</h3>{fee_badge(c["fee"])}{f'<p>{e(meta)}</p>' if meta else ""}</header>
          <ul class="cl-ses">
            {(chr(10) + "            ").join(ses)}
          </ul>
        </article>''')

    roles = {c["role"] for c in p["contacts"]}
    whom = "·".join(r for r in ("보유자", "전승교육사") if r in roles)
    tels = []
    for c in p["contacts"]:
        mine = [f'{DAYS[s["day"] - 1]} {s["start"]}' for cl, s in sessions(p) if c["name"] in s["teacher"]]
        seen, uniq = set(), []
        for x in mine:
            if x not in seen:
                seen.add(x); uniq.append(x)
        sm = " · ".join(uniq[:4]) + (" 외" if len(uniq) > 4 else "")
        tels.append(f'<div><dt>{e(c["role"])} {e(c["name"])}{f"<small>{sm}</small>" if sm else ""}</dt><dd><a href="{tel(c["tel"])}">{c["tel"]}</a></dd></div>')
    tels.append(f'<div><dt>전수교육관<small>대표 전화</small></dt><dd><a href="{tel(D["office"])}">{D["office"]}</a></dd></div>')

    more = []
    exp = extra.get("exp")
    more.append(f'<li><a href="{pre}learn.html#{extra.get("exp_id", "apply")}"><b>단체 체험</b><span>{e(exp) if exp else "학교·기관·단체 신청서 접수"}</span></a></li>')
    if "보유자" in roles or "trans" in extra:
        more.append(f'<li><a href="{pre}learn.html#how"><b>전수교육</b><span>{e(extra.get("trans", "보유자 상담 → 전수생 등록 → 전수교육"))}</span></a></li>')
    if p["classes"]:
        more.append(f'<li><a href="{pre}learn.html?item={p["slug"]}#timetable"><b>교육 시간표</b><span>전 종목 <span data-edu-month>{FY}년 {FM}월</span> 시간표</span></a></li>')
    else:
        more.append(f'<li><a href="{pre}learn.html#timetable"><b>교육 시간표</b><span>전 종목 <span data-edu-month>{FY}년 {FM}월</span> 시간표</span></a></li>')

    if p["classes"]:
        top = f'''      <div class="cls">
{chr(10).join(blocks)}
      </div>
      <h3 class="edu-sub">신청·문의</h3>
      <p class="edu-note">정규 교육 수강 신청 및 문의는 지도 {whom}에게 직접 하시기 바랍니다.</p>'''
    else:
        top = '''      <h3 class="edu-sub">문의</h3>'''
    return f'''  <section class="section edu" id="learn" aria-labelledby="learn-h">
    <div class="wrap">
      <div class="tt-hd">
        <h2 id="learn-h">교육·신청</h2>
        {'<p class="tt-basis">2026 교육 프로그램 기준</p>' if p["classes"] else ""}
      </div>
{top}
      <dl class="tel-list" id="contact">
        {(chr(10) + "        ").join(tels)}
      </dl>
      <ul class="edu-more">
        {(chr(10) + "        ").join(more)}
      </ul>
    </div>
  </section>
'''


def between(s, tag, new):
    a, b = f"<!-- EDU:{tag} -->", f"<!-- /EDU:{tag} -->"
    i, j = s.index(a), s.index(b)
    return s[:i + len(a)] + "\n" + new + s[j:]


# ------------------------------------------------------------------ 종목 쪽 (19종목)
YT_NOTE = "대구광역시 무형유산 전수교육관 유튜브"


def head_html(title, desc, og, pre):
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex, nofollow">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | 대구광역시 무형유산 전수교육관</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)} | 대구광역시 무형유산 전수교육관">
{f'<meta property="og:image" content="{pre}{og}">' if og else ""}
<meta name="theme-color" content="#fbfbf9">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&amp;family=IBM+Plex+Sans+KR:wght@400;500;600;700&amp;display=swap">
<link rel="stylesheet" href="{pre}assets/style.css?v={V}">
</head>
'''


def chrome(gosan):
    """머리띠와 바닥글은 고산농악 쪽의 것을 그대로 쓴다"""
    head = re.search(r'<a class="skip".*?</header>', gosan, re.S).group(0)
    foot = re.search(r'<footer class="site-foot">.*?</footer>', gosan, re.S).group(0)
    head = re.sub(r'<a href="\.\./en/heritage/gosan-nongak\.html"', '<a href="../en/index.html#heritage"', head)
    return head, foot


def people_roles(ppl):
    """구실 이름을 나온 순서대로 (괄호 안 말은 뗌): 보유자, 명예보유자, 전승교육사"""
    out = []
    for q in ppl:
        r = q["role"].split("(")[0]
        if r not in out:
            out.append(r)
    return out


def build_page(slug, c, gosan):
    p = PROG[slug]
    head, foot = chrome(gosan)
    kind = D["kinds"][p["kind"]]
    vids = c.get("videos") or []
    acts = ['<a class="btn btn-line" href="#learn">교육·신청</a>', '<a class="btn btn-line" href="#about-h">종목 소개</a>']
    if vids:
        acts.append('<a class="btn btn-line" href="#video-h">영상</a>')
    if c.get("people"):
        acts.append(f'<a class="btn btn-line" href="#people-h">{people_roles(c["people"])[0]}</a>')
    facts = "\n          ".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in c.get("facts", []))
    body = "\n        ".join(f"<p>{e(x)}</p>" for x in c.get("body", []))
    secs = ""
    for s in c.get("sections", []):
        ps = "\n        ".join(f"<p>{e(x)}</p>" for x in s["paragraphs"])
        secs += f'\n      <div class="prose about-sec">\n        <h3>{e(s["title"])}</h3>\n        {ps}\n      </div>'
    about = f'''  <section class="section" aria-labelledby="about-h">
    <div class="wrap split">
      <div>
        <h2 id="about-h">종목 소개</h2>
        <dl class="facts">
          {facts}
        </dl>
      </div>
      <div class="about-body{" about-stack" if secs else ""}">
      <div class="prose">
        {body}
      </div>{secs}
      </div>
    </div>
  </section>
'''
    video = ""
    if vids:
        figs = "\n        ".join(
            f'<figure class="yt" data-yt="{v["id"]}"><button type="button" class="yt-play"><img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360"><span class="pv-ic" aria-hidden="true"></span><span class="sr-only">영상 재생</span></button><figcaption><b>{e(v["title"])}</b><span>{e(v["meta"])}</span></figcaption></figure>'
            for v in vids)
        video = f'''  <section class="section vid" id="video" aria-labelledby="video-h">
    <div class="wrap">
      <h2 id="video-h">영상</h2>
      <div class="yts yts-{min(len(vids), 3)}">
        {figs}
      </div>
      <p class="src">{YT_NOTE}</p>
    </div>
  </section>
'''
    people = ""
    ppl = c.get("people", [])
    if ppl:
        cards, minis = [], []
        for q in ppl:
            ph = q.get("img")
            alt = f'{p["name"]} {q["role"]} {q["name"]}'
            rows = [f"<li><time>{e(y)}</time><span>{e(t)}</span></li>" for y, t in q.get("timeline", [])]
            rows += [f"<li><time>현재</time><span>{e(t)}</span></li>" for t in q.get("now", [])]
            if not (rows or q.get("summary") or q.get("titles") or q.get("more")):
                fig = f'<img src="../{ph}" alt="{e(alt)}" loading="lazy" width="180" height="360">' if ph else ""
                minis.append(f'<li{" class=\"has-ph\"" if ph else ""}>{fig}<span>{e(q["role"])}</span><b>{e(q["name"])}</b></li>')
                continue
            han = f'<span lang="ko-Hani">{e(q["hanja"])}</span>' if q.get("hanja") else ""
            ti = '<ul class="pp-ti">' + "".join(f"<li>{e(t)}</li>" for t in q["titles"]) + "</ul>" if q.get("titles") else ""
            mo = '<ul class="pp-ti">' + "".join(f"<li>{e(t)}</li>" for t in q["more"]) + "</ul>" if q.get("more") else ""
            KEEP = 6
            if len(rows) > KEEP + 2:
                tl = (f'<ol class="pp-tl">{"".join(rows[:KEEP])}</ol>'
                      f'<details class="pp-more"><summary><span>약력 더 보기</span><i>{len(rows) - KEEP + len(q.get("more", []))}</i></summary>'
                      f'<ol class="pp-tl">{"".join(rows[KEEP:])}</ol>{mo}</details>')
            else:
                tl = (f'<ol class="pp-tl">{"".join(rows)}</ol>' if rows else "") + mo
            cls = "pp" + ("" if ph else " pp-noph")
            fig = (f'<figure class="pp-ph{" is-cut" if q.get("cut") else ""}"><img src="../{ph}" alt="{e(alt)}" loading="lazy" width="360" height="360"></figure>' if ph else "")
            cards.append(f"""        <article class="{cls}">
          {fig}
          <div class="pp-tx">
            <p class="pp-role">{e(q["role"])}</p>
            <h3 class="pp-name">{e(q["name"])}{han}</h3>
            {f'<p class="pp-sum">{e(q["summary"])}</p>' if q.get("summary") else ""}
            {ti}{tl}
          </div>
        </article>""")
        title = "·".join(people_roles(ppl))
        mini = f'\n      <ul class="pp-minis">{"".join(minis)}</ul>' if minis else ""
        cardh = f'\n      <div class="pps">\n{chr(10).join(cards)}\n      </div>' if cards else ""
        people = f"""  <section class="section ppl" id="people" aria-labelledby="people-h">
    <div class="wrap">
      <h2 id="people-h">{title}</h2>{cardh}{mini}
    </div>
  </section>
"""
    desc = f'{p["des"]} {p["name"]}의 종목 소개와 교육 시간, 신청 안내.'
    return head_html(p["name"], desc, c.get("og"), "../") + f'''<body>
{head}

<main id="main">
<section class="sub-visual">
    <img src="../assets/img/center-side.webp" alt="" width="1280" height="960">
    <p class="sv-title">대구광역시 무형유산</p>
    <nav class="loc" aria-label="현재 위치"><ol><li><a href="../index.html" class="loc-home"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11l9-8 9 8v10h-6v-6H9v6H3z"/></svg><span class="sr-only">처음으로</span></a></li><li>대구광역시 무형유산</li><li>{kind}</li><li><span aria-current="page">{e(p["name"])}</span></li></ol></nav>
  </section>

  <section class="section page-intro">
    <div class="wrap">
      <p class="pill">{kind}</p>
      <h1>{e(p["name"])}</h1>
      <p class="lede">{e(c.get("lede", ""))}</p>
      <div class="actions">
        {(chr(10) + "        ").join(acts)}
      </div>
    </div>
  </section>

{build_learn(p)}
{about}
{video}{people}
</main>

{foot}
<script src="../assets/site.js?v=1222c"></script>
<script src="../assets/edu-data.js?v={V}"></script>
<script src="../assets/edu.js?v={V}"></script>
</body>
</html>
'''


def main():
    ch = []
    if build_data_js():
        ch.append("assets/edu-data.js")
    s = rd("learn.html")
    s2 = between(s, "TT", build_tt() + "\n" + build_matrix() + "  ")
    if wr("learn.html", s2):
        ch.append("learn.html")
    g = rd("heritage/gosan-nongak.html")
    g2 = between(g, "LEARN", build_learn(PROG["gosan-nongak"], extra=dict(
        exp="꽹과리·장구·북·소고 체험 및 판놀이 · 신청서 접수", exp_id="gosan-exp",
        trans="초급반 수료 후 보유자 상담 → 전수생 등록 → 전수교육")) + "  ")
    if wr("heritage/gosan-nongak.html", g2):
        ch.append("heritage/gosan-nongak.html")
    hd = os.path.join(ROOT, "data", "heritage")
    made = 0
    if os.path.isdir(hd):
        for fn in sorted(os.listdir(hd)):
            if not fn.endswith(".json"):
                continue
            slug = fn[:-5]
            c = json.loads(rd(f"data/heritage/{fn}"))
            if wr(f"heritage/{slug}.html", build_page(slug, c, g2)):
                ch.append(f"heritage/{slug}.html")
            made += 1
    print("pages from data/heritage:", made)
    print("changed:", ", ".join(ch) if ch else "(none)")


if __name__ == "__main__":
    main()
