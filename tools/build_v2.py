# 시안 B(대장 형식) 첫 화면: v2/index.html, v2/en/index.html 생성
# 실행: python -X utf8 tools/build_v2.py
import io, os

V = '1229a'

# 영문 풀이는 「국가유산명칭 영문표기 기준 규칙」(국가유산청예규) 제25조와 별표 용어를 따름. 국가 2종목은 국가유산청 공식 영문명,
# 시 지정 18종목은 공식 영문명이 없어 같은 갈래 국가 종목 표기에 맞춰 적음 (2026-12-29)
# (슬러그, 국문, 로마자, 영문 풀이, 지정 N=국가 C=대구광역시, 갈래, 사진들, 사진 속 인물, 종목 페이지)
ITEMS = [
    ('jogakjang', '조각장', 'Jogakjang', 'Metal Engraving', 'N', 'gi', ['her-cut/jogakjang.webp?v=3'], 'h', None),
    ('somokjang', '소목장', 'Somokjang', 'Wood Furniture Making', 'N', 'gi', ['her-cut/somokjang.webp?v=3'], 'h', None),
    ('daegojang', '대고장', 'Daegojang', 'Drum Making', 'C', 'gi', ['her/daegojang.jpg'], 'h', None),
    ('dancheongjang', '단청장', 'Dancheongjang', 'Ornamental Painting', 'C', 'gi', ['her-cut/dancheongjang.webp?v=3'], 'h', None),
    ('mopiljang', '모필장', 'Mopiljang', 'Brush Making', 'C', 'gi', ['her-cut/mopiljang.webp?v=3'], 'h', None),
    ('changhojang', '창호장', 'Changhojang', 'Windows and Doors Making', 'C', 'gi', ['her-cut/changhojang.webp?v=3'], 'h', None),
    ('hahyangju', '하향주', 'Hahyangju', 'Hahyangju Liquor', 'C', 'gi', ['her/hahyangju.jpg'], 'h', None),
    ('gosan-nongak', '고산농악', 'Gosan Nongak', 'Farmers’ Performance of Gosan', 'C', 'yg', ['her-cut/gosan-nongak.webp?v=3'], 'h', 'heritage/gosan-nongak.html'),
    ('gongsan-nongyo', '공산농요', 'Gongsan Nongyo', 'Farmers’ Song of Gongsan', 'C', 'yg', ['her-cut/gongsan-nongyo.webp?v=3'], 'h', None),
    ('nalmoe-bukchum', '날뫼북춤', 'Nalmoe Bukchum', 'Drum Dance of Nalmoe', 'C', 'yg', ['her-cut/nalmoe-bukchum.webp?v=3'], 'h', None),
    ('habin-deulsori', '달성하빈들소리', 'Dalseong Habin Deulsori', 'Farmers’ Song of Habin, Dalseong', 'C', 'yg', ['her-cut/habin-deulsori.webp?v=3'], 'h', None),
    ('uksu-nongak', '욱수농악', 'Uksu Nongak', 'Farmers’ Performance of Uksu', 'C', 'yg', ['her-cut/uksu-nongak.webp?v=3'], 'h', None),
    ('cheonwang-megi', '천왕메기', 'Cheonwangmegi', 'Village Ritual', 'C', 'yg', ['her-cut/cheonwang-megi.webp?v=3'], 'h', None),
    ('gagok', '가곡', 'Gagok', 'Lyric Song Cycles Accompanied by an Orchestra', 'C', 'yi', ['her-cut/gagok.webp?v=3'], 'h', None),
    ('dongbu-minyo', '동부민요', 'Dongbu Minyo', 'Folk Song of the Eastern Provinces', 'C', 'yi', ['her-cut/dongbu-minyo.webp?v=3'], 'h', None),
    ('salpurichum', '살풀이춤', 'Salpurichum', 'Exorcism Dance', 'C', 'yi', ['her/salpurichum-1.jpg', 'her/salpurichum-2.jpg'], 'i', None),
    ('sugeonchum', '수건춤', 'Sugeonchum', 'Towel Dance', 'C', 'yi', ['her-cut/sugeonchum.webp?v=3'], 'h', None),
    ('yeongje-sijo', '영제시조', 'Yeongjesijo', 'Yeongnam-style Sijo Singing', 'C', 'yi', ['her-cut/yeongje-sijo.webp?v=3'], 'h', None),
    ('simcheongga', '판소리 심청가', 'Pansori Simcheongga', 'Epic Chant, Song of Sim Cheong', 'C', 'yi', ['her-cut/simcheongga.webp?v=3'], 'h', None),
    ('heungboga', '판소리 흥보가', 'Pansori Heungboga', 'Epic Chant, Song of Heungbo', 'C', 'yi', ['her/heungboga-1.jpg', 'her/heungboga-2.jpg'], 'i', None),
]
KINDS = ['gi', 'yg', 'yi']
# 고산농악 연행 순서 (국문, 영문 쪽 이름, 영문 쪽 곁말, 고유 놀이마당 여부). 놀이마당 이름은 로마자, 뜻풀이는 곁말로
MADANG = [
    ('길메구', 'Entrance', 'Gilmegu', 0), ('우장작괭이', 'Bow', 'Ujangjakgwaengi', 0), ('태극놀이', 'Taegeuk Nori', 'Taegeuk pattern', 0),
    ('이열놀이', 'Iyeol Nori', 'Two-line play', 1), ('오열놀이', 'Oyeol Nori', 'Five-line play', 0), ('닭쫓기', 'Dakjjotgi', 'Hen chase', 1),
    ('오동놀이', 'Odong Nori', 'Five-hamlet play', 1), ('멍석말이', 'Meongseok Mari', 'Straw-mat roll', 0), ('농사굿', 'Nongsagut', 'Farming play', 0),
    ('판굿', 'Pangut', 'Display of skills', 0), ('살풀이', 'Salpuri', '', 0), ('인사와 퇴장', 'Bow and exit', '', 0),
]

KO = dict(
    lang='ko', root='../', home='../', other='en/index.html', title='대구광역시 무형유산 전수교육관',
    desc='국가·대구광역시 무형유산 20종목의 전수교육, 상설 전시, 단체 체험, 시설 사용 안내.',
    skip='본문 바로가기', name='대구광역시 무형유산 전수교육관', name2='Daegu Intangible Cultural Heritage Training Center',
    nav=[('about.html', '기관 소개'), ('#heritage', '대구광역시 무형유산'), ('learn.html', '배우기·체험'), ('visit.html', '관람 안내'), ('board/notice.html', '알림마당')],
    menu='메뉴', navl='주 메뉴', langl='언어',
    lead='국가&#8288;·&#8288;대구광역시 무형유산 20종목의 기&#8288;·&#8288;예능을 전승하는&nbsp;곳입니다.',
    today=[('전시실', '<span class="t-big">매일 9:00~18:00</span>'), ('관람료', '무료'), ('휴관', '매년 1월 1일, 설날 연휴, 추석 연휴'), ('전화', '<a class="lk" href="tel:+82533417755">053-341-7755</a> <small>평일 9:00~18:00</small>')],
    photo_alt='유리 정면에 기관 이름이 붙은 전수교육관 건물과 담쟁이로 덮인 옆면', cap1='대구광역시 무형유산 전수교육관 정면', cap2='대구삼성창조캠퍼스 기숙사 E동',
    reg_h='국가·대구광역시 무형유산 20종목', reg_sub='20 items of National and Daegu Intangible Cultural Heritage', flt_l='종목 분류',
    all='전체', kinds={'gi': ('기능종목', 'Craftsmanship'), 'yg': ('예능 단체종목', 'Group performing arts'), 'yi': ('예능 개인종목', 'Individual performing arts')},
    unit='%d종목', lv={'N': '국가무형유산', 'C': '대구광역시 무형유산'}, who={'h': '%s 보유자', 'i': '%s 전승교육사'}, more='종목 소개',
    tri_h='배우기·체험', tri_sub='Classes, group experiences and use of facilities',
    tri=[('learn.html#list-h', '정규 교육', 'Regular classes', '종목별 개설 반·시간, 보유자·전승교육사 연락처', '종목별 교육 일정'),
         ('learn.html', '단체 체험', 'Group experiences', '보유자·전승교육사 정규 교육, 단체 체험 안내', '교육·체험 신청'),
         ('visit.html#rent-h', '시설 사용', 'Use of facilities', '공방·교육실·전시실 사용 안내', '시설 사용 안내')],
    ft_kind='예능 단체종목', ft_h='고산농악', ft_h2='Gosan Nongak',
    ft_lead='고산농악은 1984년 대구광역시 무형유산 제1호로 지정되었습니다. 수성구 대흥동의 다섯 뜸이 정월대보름 동제 때 연행해 온 농악으로, 오동놀이와 닭쫓기 등 고유의 놀이마당이 전승되고 있습니다.',
    ft_dl=[('지정', '대구광역시 무형유산 제1호'), ('전승 지역', '대구광역시 수성구 대흥동'), ('보유자', '황선우')],
    ft_alt='상모를 쓰고 꽹과리를 치는 고산농악 보유자', ft_cap1='고산농악 보유자', ft_cap2='',
    ft_a=[('heritage/gosan-nongak.html', '종목 소개'), ('heritage/gosan-nongak.html#learn', '수강·문의 안내')],
    md_h='연행 순서', md_own='고산농악 고유의 놀이마당',
    pl_h='시설과 오시는 길', pl_sub='Facilities and directions', pl_alt='전수교육관 글자가 붙은 담쟁이 정면', pl_cap1='대구광역시 무형유산 전수교육관 정면', pl_cap2='',
    facts=[('주소', '<span class="addr"><span data-addr>대구광역시 북구 호암로 51 대구삼성창조캠퍼스 기숙사 E동</span><button class="copy" type="button" data-copy data-ok="복사됨">주소 복사</button></span><small>사무실 E동 102호</small>'),
           ('규모', '지상 1·2층, 1,693㎡'), ('시설', '공방, 예능교육실, 공동강의실, 상설전시실'),
           ('도시철도', '1호선 대구역 도보 약 17분<small>3호선 북구청역 1번 출구, 북구청건너 정류장에서 232번·523번 버스</small>'),
           ('버스', '대구삼성창조캠퍼스1·2 정류장 232, 232-1, 523<small>대구삼성창조캠퍼스3·4 정류장 410, 410-1, 503, 653, 706, 급행2, 북구4</small>'),
           ('자가용', '내비게이션 검색어 대구삼성창조캠퍼스')],
    pl_a=[('visit.html#way', '약도와 교통 안내'), ('visit.html#layout', '교육관 배치도')],
    rooms=[('r103.webp', '103호', '기획전시 공연실'), ('somok.webp', '104호', '소목장'), ('jeonsi.webp', '204호', '전시실')],
    f_h=['관람', '연락처'], f_visit=['전시실 매일 9:00~18:00, 무료', '휴관 매년 1월 1일, 설날 연휴, 추석 연휴'],
    f_addr=['대구광역시 북구 호암로 51 대구삼성창조캠퍼스 기숙사 E동', '전화 <a href="tel:+82533417755">053-341-7755</a>'],
    sns=['유튜브', '인스타그램'], ext='새 창',
    js=dict(open='관람 가능', until='%s까지', pre='%s 개관', post='관람 시간 종료', shut='휴관', days=['일', '월', '화', '수', '목', '금', '토'], hall='전시실'),
)
EN = dict(
    lang='en', root='../../', home='../../en/', other='../index.html', title='Daegu Intangible Cultural Heritage Training Center',
    desc='Successor training, permanent exhibition, group experiences and use of facilities for 20 items of National and Daegu Intangible Cultural Heritage.',
    skip='Skip to content', name='Daegu Intangible Cultural Heritage Training Center', name2='대구광역시 무형유산 전수교육관',
    nav=[('about.html', 'About'), ('#heritage', 'Heritage'), ('learn.html', 'Classes'), ('visit.html', 'Visit')],
    menu='Menu', navl='Main', langl='Language',
    lead='The Center passes on the craftsmanship and performing arts of 20 items of National and Daegu Intangible Cultural Heritage.',
    today=[('Exhibition room', '<span class="t-big">Daily 9:00–18:00</span>'), ('Admission', 'Free'), ('Closed', 'January 1, Seollal (Lunar New Year) holidays, Chuseok holidays'), ('Phone', '<a class="lk" href="tel:+82533417755">+82-53-341-7755</a> <small>weekdays 9:00–18:00</small>')],
    photo_alt='The Center’s glass front with its name in Korean, and its ivy-covered side wall', cap1='Front of the Center', cap2='Dormitory E-dong, Daegu Samsung Creative Campus',
    reg_h='National and Daegu Intangible Cultural Heritage: 20 items', reg_sub='국가·대구광역시 무형유산 20종목', flt_l='Filter by category',
    all='All', kinds={'gi': ('Craftsmanship', '기능종목'), 'yg': ('Group performing arts', '예능 단체종목'), 'yi': ('Individual performing arts', '예능 개인종목')},
    unit='%d', lv={'N': 'National Intangible Cultural Heritage', 'C': 'Daegu Intangible Cultural Heritage'}, lvs={'N': 'National', 'C': 'Daegu'}, who={'h': 'Holder of %s', 'i': 'Instructor for successor training, %s'}, more='Details',
    tri_h='Classes and experiences', tri_sub='배우기·체험',
    tri=[('learn.html#list-h', 'Regular classes', '정규 교육', 'Classes and times by item; contact details of holders and instructors for successor training', 'Classes by item'),
         ('learn.html', 'Group experiences', '단체 체험', 'Regular classes by holders and instructors for successor training; group experiences', 'Classes and experiences'),
         ('visit.html#rent-h', 'Use of facilities', '시설 사용', 'Workshops, performing arts rooms and exhibition room', 'Use of facilities')],
    ft_kind='Group performing arts', ft_h='Gosan Nongak', ft_h2='고산농악',
    ft_lead='Gosan Nongak was designated Daegu Intangible Cultural Heritage No. 1 in 1984. It is the nongak (farmers’ performance) that the five hamlets of Daeheung-dong, Suseong-gu have performed at the village rite on the first full moon of the lunar year. Segments unique to it, such as Odong Nori and Dakjjotgi, are passed on.',
    ft_dl=[('Designation', 'Daegu Intangible Cultural Heritage No. 1'), ('Area of transmission', 'Daeheung-dong, Suseong-gu, Daegu'), ('Holder', 'Hwang Seonu')],
    ft_alt='The holder of Gosan Nongak wearing a sangmo hat and playing the kkwaenggwari (small gong)', ft_cap1='Holder of Gosan Nongak', ft_cap2='',
    ft_a=[('heritage/gosan-nongak.html', 'About Gosan Nongak'), ('heritage/gosan-nongak.html#learn', 'Classes and inquiries')],
    md_h='Order of performance', md_own='Unique to Gosan Nongak',
    pl_h='Facilities and directions', pl_sub='시설과 오시는 길', pl_alt='Ivy-covered front wall with the Center’s name', pl_cap1='Front of the Center', pl_cap2='',
    facts=[('Address', '<span class="addr"><span data-addr>Dormitory E-dong, Daegu Samsung Creative Campus, 51 Hoam-ro, Buk-gu, Daegu</span><button class="copy" type="button" data-copy data-ok="Copied">Copy address</button></span><small>Office: Room 102, E-dong</small>'),
           ('Size', '1st and 2nd floors, 1,693 m²'), ('Facilities', 'Workshops, performing arts rooms, lecture room, permanent exhibition room'),
           ('Subway', 'Line 1, Daegu Station: about 17 minutes on foot<small>Line 3, Buk-gu Office Station, Exit 1: bus 232 or 523 from the <span lang="ko">북구청건너</span> stop (opposite Buk-gu Office)</small>'),
           ('Bus', 'Daegu Samsung Creative Campus 1 and 2 stops: 232, 232-1, 523<small>Daegu Samsung Creative Campus 3 and 4 stops: 410, 410-1, 503, 653, 706, Express 2, Buk-gu 4</small>'),
           ('By car', 'Navigation search term: <span lang="ko">대구삼성창조캠퍼스</span> (Daegu Samsung Creative Campus)')],
    pl_a=[('visit.html#way', 'Map and directions'), ('visit.html#layout', 'Floor plan')],
    rooms=[('r103.webp', 'Room 103', 'Exhibition and Performance Room'), ('somok.webp', 'Room 104', 'Somokjang'), ('jeonsi.webp', 'Room 204', 'Exhibition room')],
    f_h=['Visit', 'Contact'], f_visit=['Exhibition room: daily 9:00–18:00, free', 'Closed: January 1, Seollal (Lunar New Year) holidays, Chuseok holidays'],
    f_addr=['Dormitory E-dong, Daegu Samsung Creative Campus, 51 Hoam-ro, Buk-gu, Daegu', '<a href="tel:+82533417755">+82-53-341-7755</a>'],
    sns=['YouTube', 'Instagram'], ext='opens in a new tab',
    js=dict(open='Open now', until='until %s', pre='Opens at %s', post='Closed for today', shut='Closed today', days=['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'], hall='Exhibition room'),
)


def build(T):
    ko = T['lang'] == 'ko'
    R, H = T['root'], T['home']
    img = R + 'assets/img/'

    def href(h):
        return h if h.startswith('#') else H + h

    o = []
    w = o.append
    w('<!DOCTYPE html>\n<html lang="%s" class="no-js">\n<head>\n<meta charset="utf-8">\n<meta name="robots" content="noindex, nofollow">' % T['lang'])
    w('<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>%s</title>\n<meta name="description" content="%s">' % (T['title'], T['desc']))
    w('<meta name="theme-color" content="#f4f6f3">\n<link rel="alternate" hreflang="%s" href="%s">' % ('en' if ko else 'ko', T['other']))
    w('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>')
    w('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;500;600;700&amp;display=swap">')
    w('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">')
    css = ('' if ko else '../') + 'v2.css?v=' + V
    w('<link rel="stylesheet" href="%s">\n<script>document.documentElement.className="js"</script>\n</head>\n<body>' % css)
    w('<a class="skip" href="#main">%s</a>' % T['skip'])

    # 머리
    w('<header class="h" data-head>\n  <div class="wrap h-in">')
    w('    <a class="h-brand" href="%s"><b>%s</b><small lang="%s">%s</small></a>' % ('index.html', T['name'], 'en' if ko else 'ko', T['name2']))
    w('    <nav id="nav" class="h-nav" aria-label="%s">' % T['navl'])
    for h, t in T['nav']:
        w('      <a href="%s">%s</a>' % (href(h), t))
    w('    </nav>')
    k = '<a href="%s" lang="ko" hreflang="ko"%s>한국어</a>' % ('index.html' if ko else T['other'], ' aria-current="true"' if ko else '')
    e = '<a href="%s" lang="en" hreflang="en"%s>English</a>' % (T['other'] if ko else 'index.html', '' if ko else ' aria-current="true"')
    w('    <div class="h-lang" role="group" aria-label="%s">%s%s</div>' % (T['langl'], k, e))
    w('    <button class="h-menu" type="button" aria-expanded="false" aria-controls="nav" data-menu>%s</button>' % T['menu'])
    w('  </div>\n</header>\n\n<main id="main">')

    # 첫 화면
    w('  <section class="hero" aria-labelledby="hero-h">\n    <div class="wrap hero-grid">\n      <div class="hero-text">\n        <div>')
    if ko:
        w('          <p class="hero-en" lang="en">%s</p>' % T['name2'])
        w('          <p class="hero-lead">%s</p>' % T['lead'])
    else:
        w('          <h1 id="hero-h" class="hero-h1"><small>Daegu</small>Intangible Cultural Heritage Training Center</h1>')
        w('          <p class="hero-lead en">%s</p>' % T['lead'])
    w('        </div>\n        <dl class="today">')
    for i, (dt, dd) in enumerate(T['today']):
        extra = ' <span class="now" data-now hidden><i></i><span></span></span>' if i == 0 else ''
        w('          <div><dt>%s</dt><dd>%s%s</dd></div>' % (dt, dd, extra))
    w('        </dl>\n      </div>')
    w('      <figure class="hero-photo"><div class="ph"><img src="%scenter-front.webp" alt="%s" width="1600" height="901" fetchpriority="high"></div><figcaption class="cap"><span>%s</span><span>%s</span></figcaption></figure>' % (img, T['photo_alt'], T['cap1'], T['cap2']))

    def chars(s, n0):
        out, n = [], n0
        for ch in s:
            if ch == ' ':
                out.append(' ')
            else:
                out.append('<i style="--i:%d">%s</i>' % (n, ch))
                n += 1
        return ''.join(out), n
    a, n = chars('대구광역시', 0)
    b, n = chars('무형유산 전수교육관', n)
    tag = 'h1' if ko else 'p'
    w('      <%s%s class="vt" lang="ko" aria-label="대구광역시 무형유산 전수교육관"><span class="vt-a" aria-hidden="true">%s</span><span class="vt-b" aria-hidden="true">%s</span></%s>' % (tag, ' id="hero-h"' if ko else '', a, b, tag))
    w('    </div>\n  </section>\n')

    # 종목 대장
    w('  <section class="sec" id="heritage" aria-labelledby="reg-h">\n    <div class="wrap reg">\n      <div class="reg-side">')
    w('        <div><h2 id="reg-h" class="sec-h">%s</h2><p class="sec-sub" lang="%s">%s</p></div>' % (T['reg_h'], 'en' if ko else 'ko', T['reg_sub']))
    w('        <div class="flt" role="group" aria-label="%s">' % T['flt_l'])
    w('          <button type="button" data-f="all" aria-pressed="true"><b>%s</b><span>%s</span></button>' % (T['all'], T['unit'] % len(ITEMS)))
    for kd in KINDS:
        cnt = sum(1 for it in ITEMS if it[5] == kd)
        w('          <button type="button" data-f="%s" aria-pressed="false"><b>%s</b><span>%s</span></button>' % (kd, T['kinds'][kd][0], T['unit'] % cnt))
    w('        </div>')
    w('        <figure class="pv" data-pv aria-hidden="true"><div class="pv-frame"></div><figcaption class="pv-cap"><b></b><small></small><small></small></figcaption></figure>')
    w('        <p class="legend"><span><i class="mk n"></i>%s</span><span><i class="mk"></i>%s</span></p>' % (T['lv']['N'], T['lv']['C']))
    w('      </div>\n      <div class="reg-list">')
    for kd in KINDS:
        its = [it for it in ITEMS if it[5] == kd]
        w('        <div class="grp" data-k="%s">\n          <div class="grp-h"><h3>%s</h3><small lang="%s">%s</small><span>%s</span></div>\n          <ul>' % (kd, T['kinds'][kd][0], 'en' if ko else 'ko', T['kinds'][kd][1], T['unit'] % len(its)))
        for slug, kn, rn, gl, lv, _, ims, who, page in its:
            page = 'heritage/%s.html' % slug if (ko or page) else None   # 국문은 20종목 모두 종목 쪽이 있음
            nm = kn if ko else rn
            alt = T['who'][who] % nm
            th = ''.join('<img src="%s%s" alt="%s" width="%d" height="360" loading="lazy" decoding="async">' % (img, s, alt if i == 0 else '', 360 // len(ims)) for i, s in enumerate(ims))
            if ko:
                names = '<b>%s</b><small lang="en">%s (%s)</small>' % (kn, rn, gl)
            else:
                names = '<b>%s</b><small>%s, <span lang="ko">%s</span></small>' % (rn, gl, kn)
            ds = '<i class="mk%s"></i>%s' % (' n' if lv == 'N' else '', T.get('lvs', T['lv'])[lv])
            data = ' data-n="%s" data-d="%s" data-g="%s" data-im="%s" data-fill="%d"' % (nm, T['lv'][lv], ('%s (%s)' % (rn, gl)) if ko else kn, '|'.join(img + s for s in ims), 0 if 'her-cut' in ims[0] else 1)
            inner = '<span class="th">%s</span><span class="nm">%s</span><span class="ds">%s</span>' % (th, names, ds)
            if page:
                w('            <li class="row"%s><a class="row-in" href="%s">%s<span class="go">%s</span></a></li>' % (data, H + page, inner, T['more']))
            else:
                w('            <li class="row"%s><div class="row-in">%s<span class="go"></span></div></li>' % (data, inner))
        w('          </ul>\n        </div>')
    w('      </div>\n    </div>\n  </section>\n')

    # 배우기·체험
    w('  <section class="sec" aria-labelledby="tri-h">\n    <div class="wrap">\n      <div class="tri-h"><div><h2 id="tri-h" class="sec-h">%s</h2><p class="sec-sub" lang="%s">%s</p></div></div>\n      <div class="tri">' % (T['tri_h'], 'en' if ko else 'ko', T['tri_sub']))
    for h, t, t2, p, go in T['tri']:
        w('        <a href="%s"><span><b>%s</b> <small lang="%s">%s</small></span><p>%s</p><em>%s</em></a>' % (H + h, t, 'en' if ko else 'ko', t2, p, go))
    w('      </div>\n    </div>\n  </section>\n')

    # 고산농악
    w('  <section class="sec ft" aria-labelledby="ft-h">\n    <div class="wrap">\n      <div class="ft-top">')
    w('        <figure class="ft-ph"><div class="ph"><img src="%sgosan-holder.jpg" alt="%s" width="643" height="418" loading="lazy" decoding="async"></div><figcaption class="cap"><span>%s</span><span>%s</span></figcaption></figure>' % (img, T['ft_alt'], T['ft_cap1'], T['ft_cap2']))
    w('        <div>\n          <p class="ft-kind">%s</p>\n          <h2 id="ft-h">%s<small lang="%s">%s</small></h2>\n          <p class="ft-lead">%s</p>' % (T['ft_kind'], T['ft_h'], 'en' if ko else 'ko', T['ft_h2'], T['ft_lead']))
    w('          <dl class="ft-dl">' + ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % x for x in T['ft_dl']) + '</dl>')
    w('          <p class="ft-act">' + ''.join('<a class="btn" href="%s">%s</a>' % (H + h, t) for h, t in T['ft_a']) + '</p>\n        </div>\n      </div>')
    w('      <div class="md%s">\n        <div class="md-h"><h3>%s</h3><p><i></i>%s</p></div>\n        <ol>' % ('' if ko else ' en', T['md_h'], T['md_own']))
    for i, (kn, en, rn, own) in enumerate(MADANG, 1):
        if ko:
            tx = kn
        else:
            tx = en + ('<small>%s</small>' % rn if rn else '')
        w('          <li%s><span class="no">%02d</span><span class="tx">%s</span>%s</li>' % (' class="own"' if own else '', i, tx, '<span class="sr">, %s</span>' % T['md_own'] if own else ''))
    w('        </ol>\n      </div>\n    </div>\n  </section>\n')

    # 시설과 오시는 길
    w('  <section class="sec" id="place" aria-labelledby="pl-h">\n    <div class="wrap pl">')
    w('      <figure class="pl-ph"><div class="ph"><img src="%scenter-wall-l.webp" alt="%s" width="1600" height="1200" loading="lazy" decoding="async"></div><figcaption class="cap"><span>%s</span><span>%s</span></figcaption></figure>' % (img, T['pl_alt'], T['pl_cap1'], T['pl_cap2']))
    rooms = ''.join('<figure><div class="ph"><img src="%sroom/%s" alt="" width="1000" height="561" loading="lazy" decoding="async"></div><figcaption><b>%s</b>%s</figcaption></figure>' % (img, f, a, b) for f, a, b in T['rooms'])
    o[-1] = '      <div>' + o[-1].strip() + '<div class="rooms">' + rooms + '</div></div>'
    w('      <div>\n        <h2 id="pl-h" class="sec-h">%s</h2><p class="sec-sub" lang="%s">%s</p>\n        <dl class="facts">' % (T['pl_h'], 'en' if ko else 'ko', T['pl_sub']))
    for dt, dd in T['facts']:
        w('          <div><dt>%s</dt><dd>%s</dd></div>' % (dt, dd))
    w('        </dl>\n        <p class="pl-act">' + ''.join('<a class="btn" href="%s">%s</a>' % (H + h, t) for h, t in T['pl_a']) + '</p>\n      </div>\n    </div>\n  </section>\n</main>\n')

    # 꼬리
    w('<footer class="f">\n  <div class="wrap">\n    <div class="f-grid">')
    w('      <div class="f-name"><b>%s</b><small lang="%s">%s</small></div>' % (T['name'], 'en' if ko else 'ko', T['name2']))
    w('      <div><h3>%s</h3>%s</div>' % (T['f_h'][0], ''.join('<p>%s</p>' % x for x in T['f_visit'])))
    w('      <div><h3>%s</h3>%s</div>' % (T['f_h'][1], ''.join('<p>%s</p>' % x for x in T['f_addr'])))
    w('    </div>\n    <div class="f-base"><a href="%s" lang="%s" hreflang="%s">%s</a><ul><li><a href="https://www.youtube.com/channel/UCcZ1gCFCUtjG-E9WFI5ujvw" rel="noopener">%s</a></li><li><a href="https://www.instagram.com/dgmh7755/" rel="noopener">%s</a></li></ul></div>' % (T['other'], 'en' if ko else 'ko', 'en' if ko else 'ko', 'English' if ko else '한국어', T['sns'][0], T['sns'][1]))
    w('  </div>\n</footer>')
    import json
    w('<script>window.V2=%s</script>' % json.dumps(T['js'], ensure_ascii=False))
    w('<script src="%sv2.js?v=%s"></script>\n</body>\n</html>\n' % ('' if ko else '../', V))
    return '\n'.join(o)


if __name__ == '__main__':
    os.makedirs('v2/en', exist_ok=True)
    for f, T in (('v2/index.html', KO), ('v2/en/index.html', EN)):
        io.open(f, 'w', encoding='utf-8', newline='\n').write(build(T))
        print(f)
