# 시안 C(판 형식, 젊은 감각) 첫 화면: v3/index.html, v3/en/index.html 생성
# 실행: python -X utf8 tools/build_v3.py
# 글과 자료는 시안 B(build_v2.py)의 것을 그대로 쓴다.
import io, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_v2 import ITEMS, KINDS, MADANG, KO, EN

V = '1229a'

X = {
    'ko': dict(cta=[('#heritage', '20종목 보기'), ('#place', '오시는 길')], free=('관람료', '무료'), lvs={'N': '국가', 'C': '대구광역시'},
               hall='전시실 매일 9:00~18:00', h1=('대구광역시', ['무형유산', '전수교육관']), band='국가·대구광역시 무형유산 20종목'),
    'en': dict(cta=[('#heritage', 'See the 20 items'), ('#place', 'Getting here')], free=('Admission', 'Free'), lvs={'N': 'National', 'C': 'Daegu'},
               hall='Exhibition room daily 9:00–18:00', h1=('Daegu', ['Intangible', 'Cultural Heritage', 'Training Center']), band='National and Daegu Intangible Cultural Heritage: 20 items'),
}
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M12 6l6 6-6 6"/></svg>'


def build(T):
    ko = T['lang'] == 'ko'
    C = X[T['lang']]
    R, H = T['root'], T['home']
    img = R + 'assets/img/'

    def href(h):
        return h if h.startswith('#') else H + h

    o = []
    w = o.append
    w('<!DOCTYPE html>\n<html lang="%s" class="no-js">\n<head>\n<meta charset="utf-8">\n<meta name="robots" content="noindex, nofollow">' % T['lang'])
    w('<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>%s</title>\n<meta name="description" content="%s">' % (T['title'], T['desc']))
    w('<meta name="theme-color" content="#ffd84a">\n<link rel="alternate" hreflang="%s" href="%s">' % ('en' if ko else 'ko', T['other']))
    w('<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>')
    w('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">')
    w('<link rel="stylesheet" href="%sv3.css?v=%s">' % ('' if ko else '../', V))
    w('<script>document.documentElement.className="js"</script>\n</head>\n<body>')
    w('<a class="skip" href="#main">%s</a>' % T['skip'])

    # 머리
    w('<header class="h" data-head>\n  <div class="h-in">')
    w('    <a class="h-brand" href="%s"><b>%s</b></a>' % ('index.html', T['name']))
    w('    <nav id="nav" class="h-nav" aria-label="%s"><ul>' % T['navl'])
    for h, t in T['nav']:
        w('      <li><a href="%s">%s</a></li>' % (href(h), t))
    w('    </ul></nav>')
    w('    <a class="h-lang" href="%s" lang="%s" hreflang="%s">%s</a>' % (T['other'], 'en' if ko else 'ko', 'en' if ko else 'ko', 'EN' if ko else '한국어'))
    w('    <button class="h-menu" type="button" data-menu aria-controls="nav" aria-expanded="false"><span class="sr">%s</span><i></i><i></i></button>' % T['menu'])
    w('  </div>\n</header>\n')

    w('<main id="main">')
    # 첫 화면
    w('  <section class="hero" aria-labelledby="hero-h">\n    <div class="wrap hero-in">\n      <div class="hero-t">')
    w('        <p class="chips"><span class="chip now" data-now hidden><i></i><span></span></span><span class="chip">%s</span></p>' % C['hall'])
    small, lines = C['h1']
    w('        <h1 id="hero-h" class="hero-h1%s"><small>%s</small>%s</h1>' % ('' if ko else ' en', small, ''.join('<span class="ln"><span style="--i:%d">%s</span></span> ' % (i, s) for i, s in enumerate(lines))))
    w('        <p class="hero-lead">%s</p>' % T['lead'])
    w('        <p class="hero-a"><a class="btn k" href="%s">%s%s</a><a class="btn" href="%s">%s%s</a></p>' % (C['cta'][0][0], C['cta'][0][1], ARROW, C['cta'][1][0], C['cta'][1][1], ARROW))
    w('      </div>')
    w('      <figure class="hero-ph"><div class="arch"><img src="%scenter-front.webp" alt="%s" width="1600" height="901" fetchpriority="high"></div>' % (img, T['photo_alt']))
    w('        <p class="badge"><small>%s</small><b>%s</b></p>' % C['free'])
    w('        <figcaption>%s</figcaption></figure>' % T['cap2'])
    w('    </div>\n  </section>\n')

    # 20종목 이름 띠 (아래 목록과 같은 내용이라 읽기 도구에는 숨김)
    names = ''.join('<span class="k-%s">%s</span>' % (it[5], it[1] if ko else it[2]) for it in ITEMS)
    w('  <div class="band" aria-hidden="true"><div class="band-in"><div>%s</div><div>%s</div></div></div>\n' % (names, names))

    # 20종목
    w('  <section class="sec" id="heritage" aria-labelledby="reg-h">\n    <div class="wrap">\n      <div class="sec-h">')
    w('        <h2 id="reg-h">%s</h2>' % T['reg_h'])
    w('        <div class="flt" role="group" aria-label="%s">' % T['flt_l'])
    w('          <button type="button" data-f="all" aria-pressed="true">%s<small>%d</small></button>' % (T['all'], len(ITEMS)))
    for k in KINDS:
        w('          <button type="button" class="k-%s" data-f="%s" aria-pressed="false"><i></i>%s<small>%d</small></button>' % (k, k, T['kinds'][k][0], sum(1 for it in ITEMS if it[5] == k)))
    w('        </div>\n      </div>\n      <ul class="tiles">')
    for slug, kn, ro, gl, lv, kind, ims, who, page in ITEMS:
        page = 'heritage/%s.html' % slug if (ko or page) else None   # 국문은 20종목 모두 종목 쪽이 있음
        nm = kn if ko else ro
        sub = ro if ko else '%s, <span lang="ko">%s</span>' % (gl, kn)
        cut = ims[0].startswith('her-cut/')
        pic = '<span class="pic%s">%s</span>' % (' cut' if cut else ' rnd', ''.join('<img src="%s%s" alt="" width="%d" height="360" loading="lazy" decoding="async">' % (img, s, 360 // len(ims)) for s in ims))
        inner = '<span class="tx"><b>%s</b><small>%s</small></span>%s<span class="lv%s">%s</span>' % (nm, sub, pic, ' n' if lv == 'N' else '', C['lvs'][lv])
        if page:
            w('        <li class="tile k-%s" data-k="%s"><a href="%s">%s<span class="go">%s<span class="sr">%s</span></span></a></li>' % (kind, kind, H + page, inner, ARROW, T['more']))
        else:
            w('        <li class="tile k-%s" data-k="%s"><div>%s</div></li>' % (kind, kind, inner))
    w('      </ul>\n    </div>\n  </section>\n')

    # 배우기·체험
    w('  <section class="sec" aria-labelledby="tri-h">\n    <div class="wrap">\n      <div class="sec-h"><h2 id="tri-h">%s</h2></div>\n      <ul class="tri">' % T['tri_h'])
    for i, (h, a, b, dsc, lk) in enumerate(T['tri']):
        w('        <li><a class="c%d" href="%s"><span class="tri-h"><b>%s</b><small%s>%s</small></span><span class="tri-d">%s</span><span class="tri-l">%s<i>%s</i></span></a></li>' % (i, H + h, a, '' if ko else ' lang="ko"', b, dsc, lk, ARROW))
    w('      </ul>\n    </div>\n  </section>\n')

    # 고산농악
    w('  <section class="sec" aria-labelledby="ft-h">\n    <div class="wrap">\n      <div class="ft">')
    w('        <figure class="ft-ph"><div class="arch"><img src="%sgosan-holder.jpg" alt="%s" loading="lazy" decoding="async"></div><figcaption>%s</figcaption></figure>' % (img, T['ft_alt'], T['ft_cap1']))
    w('        <div class="ft-t">\n          <p class="ft-k">%s</p>\n          <h2 id="ft-h">%s<small%s>%s</small></h2>' % (T['ft_kind'], T['ft_h'], '' if ko else ' lang="ko"', T['ft_h2']))
    w('          <p class="ft-lead">%s</p>\n          <dl class="ft-dl">' % T['ft_lead'])
    for dt, dd in T['ft_dl']:
        w('            <div><dt>%s</dt><dd>%s</dd></div>' % (dt, dd))
    w('          </dl>\n          <p class="ft-a">%s</p>\n        </div>' % ''.join('<a class="btn w" href="%s">%s%s</a>' % (H + h, t, ARROW) for h, t in T['ft_a']))
    w('        <div class="md">\n          <p class="md-h"><b>%s</b><span><i></i>%s</span></p>\n          <ol>' % (T['md_h'], T['md_own']))
    for i, (kn, en, ro, own) in enumerate(MADANG):
        w('            <li%s><span class="n">%02d</span>%s</li>' % (' class="own"' if own else '', i + 1, kn if ko else en))
    w('          </ol>\n        </div>\n      </div>\n    </div>\n  </section>\n')

    # 시설과 오시는 길
    w('  <section class="sec" id="place" aria-labelledby="pl-h">\n    <div class="wrap">\n      <div class="sec-h"><h2 id="pl-h">%s</h2></div>\n      <div class="pl">' % T['pl_h'])
    w('        <div class="pl-ph">\n          <figure class="big"><img src="%scenter-wall.webp" alt="%s" loading="lazy" decoding="async"><figcaption>%s</figcaption></figure>' % (img, T['pl_alt'], T['pl_cap1']))
    w('          <div class="rooms">%s</div>\n        </div>' % ''.join('<figure><img src="%sroom/%s" alt="" width="1000" height="561" loading="lazy" decoding="async"><figcaption><b>%s</b>%s</figcaption></figure>' % (img, f, a, b) for f, a, b in T['rooms']))
    w('        <div class="pl-t">\n          <dl class="facts">')
    for dt, dd in T['facts']:
        w('            <div><dt>%s</dt><dd>%s</dd></div>' % (dt, dd))
    w('          </dl>\n          <p class="pl-a">%s</p>\n        </div>\n      </div>\n    </div>\n  </section>' % ''.join('<a class="btn%s" href="%s">%s%s</a>' % (' k' if i == 0 else '', H + h, t, ARROW) for i, (h, t) in enumerate(T['pl_a'])))
    w('</main>\n')

    # 꼬리
    w('<footer class="f">\n  <div class="wrap">\n    <p class="f-name">%s</p>\n    <div class="f-cols">' % T['name'])
    w('      <div><h2>%s</h2><p>%s</p></div>' % (T['f_h'][0], '<br>'.join(T['f_visit'])))
    w('      <div><h2>%s</h2><p>%s</p></div>' % (T['f_h'][1], '<br>'.join(T['f_addr'])))
    w('    </div>\n    <div class="f-base"><a href="%s" lang="%s" hreflang="%s">%s</a><ul>' % (T['other'], 'en' if ko else 'ko', 'en' if ko else 'ko', 'English' if ko else '한국어'))
    w('      <li><a href="https://www.youtube.com/channel/UCcZ1gCFCUtjG-E9WFI5ujvw" target="_blank" rel="noopener">%s<span class="sr"> (%s)</span></a></li>' % (T['sns'][0], T['ext']))
    w('      <li><a href="https://www.instagram.com/dgmh7755/" target="_blank" rel="noopener">%s<span class="sr"> (%s)</span></a></li>' % (T['sns'][1], T['ext']))
    w('    </ul></div>\n  </div>\n</footer>')
    w('<script>window.V3=%s</script>' % json.dumps(T['js'], ensure_ascii=False))
    w('<script src="%sv3.js?v=%s"></script>\n</body>\n</html>\n' % ('' if ko else '../', V))
    return '\n'.join(o)


if __name__ == '__main__':
    os.makedirs('v3/en', exist_ok=True)
    for f, T in (('v3/index.html', KO), ('v3/en/index.html', EN)):
        io.open(f, 'w', encoding='utf-8', newline='\n').write(build(T))
        print(f)
