"""기존 홈페이지(dgmh.co.kr) 게시판 백업을 새 홈페이지의 board/ 아래 정적 쪽으로 옮긴다.
사용: uv run --with pillow python tools/build_boards.py "<백업 폴더>" """
import sys, os, re, json, html, shutil, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps
SRC = sys.argv[1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VER = re.search(r'style\.css\?v=([0-9a-z]+)', open(os.path.join(ROOT, 'about.html'), encoding='utf-8').read()).group(1)
BOARDS = [('notice', '공지사항'), ('gallery', '행사사진'), ('eduschedule', '교육일정'), ('work01', '활성화교육'), ('work02', '전통예술행사'), ('work03', '기능·예능 체험')]
IMGEXT = ('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp')
idx = json.load(open(os.path.join(SRC, '색인.json'), encoding='utf-8'))
E = html.escape

DATA = {}
def conv(job):
    src, dst, mx, q = job
    if os.path.exists(dst): return None
    try:
        im = Image.open(src); im = ImageOps.exif_transpose(im)
        if im.mode not in ('RGB', 'RGBA'): im = im.convert('RGBA' if 'A' in im.getbands() or im.mode == 'P' else 'RGB')
        im.thumbnail((mx, mx * 3), Image.LANCZOS); im.save(dst, 'WEBP', quality=q, method=4); return None
    except Exception as e: return '%s: %s' % (src, e)

KEEP = {'p', 'br', 'div', 'strong', 'b', 'em', 'u', 'hr', 'ul', 'ol', 'li', 'table', 'tbody', 'thead', 'tr', 'td', 'th', 'h3', 'h4', 'a', 'img', 'iframe'}
def clean(body, b, aid, names, pre):
    body = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', body, flags=re.S); body = re.sub(r'<!--.*?-->', '', body, flags=re.S)
    def tag(m):
        close, name, attrs = m.group(1), m.group(2).lower(), m.group(3) or ''
        if name not in KEEP: return ''
        if close: return '' if name in ('br', 'img', 'hr') else '</%s>' % name
        if name == 'img':
            s = re.search(r'src="([^"]+)"', attrs)
            if not s: return ''
            base = os.path.basename(s.group(1).split('?')[0]); stem = names.get(base)
            if not stem: return ''
            try: w, h = Image.open(os.path.join(ROOT, 'assets', 'board', b, str(aid), stem + '.webp')).size
            except Exception: w = h = 0
            return '<img src="%sassets/board/%s/%s/%s.webp" alt=""%s%s loading="lazy">' % (pre, b, aid, stem, ' class="bd-emo"' if 0 < w <= 48 else '', ' width="%d" height="%d"' % (w, h) if w else '')
        if name == 'a':
            h = re.search(r'href="([^"]+)"', attrs)
            if not h or h.group(1).startswith('javascript'): return '<a>'
            u = h.group(1); u = 'http://dgmh.co.kr' + u if u.startswith('/') else u
            return '<a href="%s" rel="noopener">' % E(html.unescape(u), quote=True)
        if name == 'iframe':
            s = re.search(r'src="([^"]+)"', attrs)
            if not s or 'youtube' not in s.group(1): return ''
            u = s.group(1); u = 'https:' + u if u.startswith('//') else u
            return '<iframe src="%s" title="영상" loading="lazy" allowfullscreen>' % E(u, quote=True)
        if name in ('td', 'th'):
            keep = ''.join(' %s="%s"' % (k, v) for k, v in re.findall(r'(colspan|rowspan)="(\d+)"', attrs)); return '<%s%s>' % (name, keep)
        return '<%s>' % name
    body = re.sub(r'<(/?)([a-zA-Z0-9]+)((?:\s[^>]*)?)/?>', tag, body)
    body = body.replace('&nbsp;', ' ')
    for _ in range(4): body = re.sub(r'<(div|p|a|strong|b|u|em)>\s*</\1>', '', body)
    body = re.sub(r'(<br>\s*){3,}', '<br><br>', body); body = re.sub(r'<a>(.*?)</a>', r'\1', body, flags=re.S)
    body = re.sub(r'<table>', '<div class="bd-tw"><table>', body); body = body.replace('</table>', '</table></div>')
    return re.sub(r'\n\s*\n+', '\n', body).strip()

T = open(os.path.join(ROOT, 'about.html'), encoding='utf-8').read()
HEAD = T[:T.index('<main')]; FOOT = T[T.index('<footer'):]
def page(pre, title, desc, main):
    h = HEAD
    h = re.sub(r'<title>.*?</title>', '<title>%s | 대구광역시 무형유산 전수교육관</title>' % E(title), h)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % E(desc, quote=True), h)
    h = re.sub(r'<link rel="alternate"[^>]*>\n', '', h); h = h.replace(' aria-current="page"', '')
    h = h.replace('href="board/notice.html"', 'href="board/notice.html" aria-current="page"')
    h = h.replace('href="en/about.html"', 'href="en/index.html"')
    f = FOOT
    if pre:
        fix = lambda s: re.sub(r'(href|src)="(?!https?:|#|mailto:|tel:|/)([^"]+)"', lambda m: '%s="%s%s"' % (m.group(1), pre, m.group(2)), s)
        h, f = fix(h), fix(f)
    return h + main + '\n' + f
def subvisual(pre, crumbs):
    li = ''.join('<li>%s</li>' % c for c in crumbs)
    return '''<main id="main">
  <section class="sub-visual">
    <img src="%sassets/img/center-side.webp" alt="" width="1280" height="960">
    <p class="sv-title">알림마당</p>
    <nav class="loc" aria-label="현재 위치"><ol><li><a href="%sindex.html" class="loc-home"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11l9-8 9 8v10h-6v-6H9v6H3z"/></svg><span class="sr-only">처음으로</span></a></li>%s</ol></nav>
  </section>''' % (pre, pre, li)
def tabs(pre_b, cur):
    return '<nav class="bd-tabs" aria-label="게시판">' + ''.join('<a href="%s%s.html"%s>%s<small>%d</small></a>' % (pre_b, b, ' aria-current="page"' if b == cur else '', n, len(idx[b]['posts'])) for b, n in BOARDS) + '</nav>'
def fdate(d):
    d = d.replace('/', '.'); return ('20' + d if len(d) == 8 else d)
def fsize(n): return '%.1fMB' % (n / 1048576) if n >= 1048576 else '%dKB' % max(1, n // 1024)

jobs = []; meta = {}
for b, bn in BOARDS:
    for p in idx[b]['posts']:
        aid = p['id']; sdir = os.path.join(SRC, b, aid); ddir = os.path.join(ROOT, 'assets', 'board', b, aid)
        t = open(os.path.join(sdir, '원본.html'), encoding='utf-8').read()
        a = t.find('<div class="content">'); z = t.find('<!-- 이전글', a); z = z if z > 0 else t.find('sibling-items', a)
        raw = t[a:z] if a >= 0 else ''
        att = {f[0] for f in p['files']}; names = {}; order = []
        # DATAIMG: 본문에 직접 박힌 그림(data:)을 파일로 꺼냄
        def _d(m, _n=[0]):
            import base64, tempfile
            _n[0] += 1; ext = m.group(1).split('+')[0].replace('jpeg', 'jpg'); fn = '__data_%s_%s_%d.%s' % (b, p['id'], _n[0], ext)
            tp = os.path.join(tempfile.gettempdir(), fn)
            try: open(tp, 'wb').write(base64.b64decode(re.sub(r'\s+', '', m.group(2))))
            except Exception: return m.group(0)
            DATA[fn] = tp; return 'src="%s"' % fn
        raw = re.sub(r'src="data:image/([a-z+]+);base64,([^"]+)"', _d, raw)
        for src in re.findall(r'<img[^>]*src="([^"]+)"', raw):
            base = os.path.basename(src.split('?')[0]); safe = re.sub(r'[\\/:*?"<>|\r\n\t]+', '_', html.unescape(base)).strip(' .')[:80]
            if base in DATA and base not in names:
                stem = 'i%02d' % (len(order) + 1); names[base] = stem; order.append(stem); os.makedirs(ddir, exist_ok=True); jobs.append((DATA[base], os.path.join(ddir, stem + '.webp'), 1280, 74)); continue
            for cand in (safe, base):
                if cand not in names and os.path.exists(os.path.join(sdir, cand)) and cand.lower().endswith(IMGEXT):
                    stem = 'i%02d' % (len(order) + 1); names[base] = stem; order.append(stem)
                    os.makedirs(ddir, exist_ok=True); jobs.append((os.path.join(sdir, cand), os.path.join(ddir, stem + '.webp'), 1280, 74)); break
        if order:
            src0 = next(j[0] for j in jobs if j[1] == os.path.join(ddir, order[0] + '.webp')); jobs.append((src0, os.path.join(ddir, 'th.webp'), 520, 70))
        files = []
        for n, (name, size) in enumerate(p['files']):
            os.makedirs(ddir, exist_ok=True); ext = os.path.splitext(name)[1].lower(); dst = 'f%d%s' % (n + 1, ext)
            if not os.path.exists(os.path.join(ddir, dst)): shutil.copyfile(os.path.join(sdir, name), os.path.join(ddir, dst))
            files.append((name, dst, size))
        meta[(b, aid)] = (raw, names, order, files)
with ThreadPoolExecutor(8) as ex: errs = [e for e in ex.map(conv, jobs) if e]
print('images', len(jobs), 'errors', len(errs)); [print(' ', e) for e in errs[:20]]

os.makedirs(os.path.join(ROOT, 'board'), exist_ok=True)
for b, bn in BOARDS:
    posts = sorted(idx[b]['posts'], key=lambda p: -int(p['id'])); os.makedirs(os.path.join(ROOT, 'board', b), exist_ok=True)
    for i, p in enumerate(posts):
        raw, names, order, files = meta[(b, p['id'])]; pre = '../../'
        body = clean(raw, b, p['id'], names, pre)
        _n = [0]
        def _alt(m):
            _n[0] += 1
            return '<img src="%s" alt="%s 첨부 그림 %d"' % (m.group(1), E(p['title'], quote=True), _n[0])
        body = re.sub(r'<img src="([^"]+)" alt=""(?! class="bd-emo")', _alt, body)
        body = re.sub(r'href="http://(?:www\.)?dgmh\.co\.kr/?"', 'href="%sindex.html"' % pre, body).replace('href="http://www.btac.co.kr"', 'href="https://www.btac.co.kr"')
        fl = ''
        if files: fl = '<ul class="bd-files">' + ''.join('<li><a href="%sassets/board/%s/%s/%s" download="%s">%s</a><small>%s</small></li>' % (pre, b, p['id'], d, E(n, quote=True), E(n), fsize(s)) for n, d, s in files) + '</ul>'
        newer = posts[i - 1] if i > 0 else None; older = posts[i + 1] if i + 1 < len(posts) else None
        sib = '<nav class="bd-sib" aria-label="앞뒤 글">' + ''.join('<a href="%s.html"><small>%s</small><span>%s</span></a>' % (q['id'], lab, E(q['title'])) if q else '<span></span>' for q, lab in ((newer, '다음 글'), (older, '이전 글'))) + '</nav>'
        main = subvisual(pre, ['<a href="../%s.html">%s</a>' % (b, bn), '<span aria-current="page">글</span>']) + '''
  <section class="section">
    <div class="wrap bd-post">
      <p class="pill">%s</p>
      <h1>%s</h1>
      <p class="bd-meta"><time>%s</time></p>
      %s
      <div class="bd-body">%s</div>
      %s
      <p><a class="btn btn-line" href="../%s.html">목록</a></p>
    </div>
  </section>
</main>''' % (bn, E(p['title']), fdate(p['date']), fl, body, sib, b)
        open(os.path.join(ROOT, 'board', b, p['id'] + '.html'), 'w', encoding='utf-8', newline='\n').write(page(pre, p['title'], p['title'], main))
    pre = '../'
    if b == 'gallery' or sum(1 for p in posts if meta[(b, p['id'])][2]) > len(posts) * .85 and b in ('work02', 'work03'):
        items = '<ul class="bd-grid" data-list>' + ''.join('<li><a href="%s/%s.html">%s<b>%s</b><time>%s</time></a></li>' % (b, p['id'], '<img src="%sassets/board/%s/%s/th.webp" alt="" loading="lazy">%s' % (pre, b, p['id'], '<span class="bd-cnt">사진 %d</span>' % len(meta[(b, p['id'])][2]) if len(meta[(b, p['id'])][2]) > 1 else '') if meta[(b, p['id'])][2] else '<span class="bd-noimg"></span>', E(p['title']), fdate(p['date'])) for p in posts) + '</ul>'
    else:
        items = '<ol class="bd-list" data-list>' + ''.join('<li><a href="%s/%s.html"><span class="bd-no">%d</span><b>%s</b>%s<time>%s</time></a></li>' % (b, p['id'], len(posts) - i, E(p['title']), '<i class="bd-clip" title="첨부 있음"></i>' if meta[(b, p['id'])][3] else '', fdate(p['date'])) for i, p in enumerate(posts)) + '</ol>'
    main = subvisual(pre, ['<span aria-current="page">%s</span>' % bn]) + '''
  <section class="section">
    <div class="wrap">
      <h1 class="bd-h">%s</h1>
      %s
      <div class="bd-tools"><p class="bd-count">전체 <b>%d</b>건</p><label class="bd-search"><span class="sr-only">제목 검색</span><input type="search" placeholder="제목 검색" data-q></label></div>
      %s
      <nav class="bd-pager" aria-label="쪽 이동" data-pager></nav>
    </div>
  </section>
</main>''' % (bn, tabs('', b), len(posts), items)
    open(os.path.join(ROOT, 'board', b + '.html'), 'w', encoding='utf-8', newline='\n').write(page(pre, bn, '대구광역시 무형유산 전수교육관 ' + bn, main))
    print(b, len(posts))
