from pathlib import Path
from html import escape as e
import json, re, datetime as dt
from email.utils import format_datetime
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parent
S=json.loads((ROOT/'content/site.json').read_text(encoding='utf-8'))
NAME=S['name']; BASE=S['url'].rstrip('/'); DATE=S['updated']; PARTNER=S['partner']; SOURCE=S['source']
NAV=[('/#eligible','할인 대상 강좌'),('/#professors','교수진'),('/coupon/how-to-use/','할인쿠폰'),('/blog/','자격증 정보')]
FOOT=[('/about/','사이트 소개'),('/editorial-policy/','콘텐츠 작성 기준'),('/corrections/','정보 수정 안내'),('/affiliate-disclosure/','제휴 안내'),('/terms/','이용 안내')]
PAGES={}
ANCHOR='엔지니어랩 할인쿠폰 받기'
COUPON='/coupon/how-to-use/'
EVENT=S['event']
TODAY=dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date().isoformat()
EVENT_ACTIVE=EVENT['start']<=TODAY<=EVENT['end']
HOME_TITLE='엔지니어랩 전기기사 인강 비교 | 김상훈·조경필 필기·실기'
DISCLOSURE='제휴 광고 · 가입·구매 시 운영자가 경제적 대가를 받을 수 있습니다.'
CATALOG=json.loads((ROOT/'content/catalog.json').read_text(encoding='utf-8'))
GROUPS=CATALOG['groups']; FACULTY=CATALOG['faculty']
COURSE_IMAGES={
    'cho-industrial':('/assets/images/engineerlab-cho-industrial-2027.webp','2027 조경필 전기산업기사 패스 종합 365일·필기 240일'),
    'fire-double':('/assets/images/thumb-course-fire-double.webp','소방설비기사 전기와 기계 1+1년 패스를 소개하는 썸네일 이미지'),
    'kim-all-pass':('/assets/images/thumb-course-kim-all-pass.webp','김상훈 전기 4종과 공기업 올패스를 소개하는 썸네일 이미지'),
    'kim-construction':('/assets/images/thumb-course-kim-construction.webp','김상훈 전기공사 산업기사 패스를 소개하는 썸네일 이미지'),
    'kim-electrician':('/assets/images/engineerlab-kim-electrician-2027.webp','2027 김상훈 전기기사 패스 종합 270일·필기 180일'),
    'kim-industrial':('/assets/images/engineerlab-kim-industrial-2027.webp','2027 김상훈 전기산업기사 패스 종합 270일·필기 180일'),
    'lee-fire-mechanical':('/assets/images/thumb-course-lee-fire-mechanical.webp','이종오 소방설비기사 기계 패스를 소개하는 썸네일 이미지'),
    'public-electric':('/assets/images/thumb-course-public-electric.webp','공기업 전기직 프리패스를 소개하는 썸네일 이미지'),
    'sim-fire-electric':('/assets/images/thumb-course-sim-fire-electric.webp','심승아 소방설비기사 전기 패스를 소개하는 썸네일 이미지'),
}
FACULTY_IMAGES={
    'cho-kyung-pil':('/assets/images/thumb-prof-cho-kyung-pil.webp','조경필 교수 소개 썸네일 이미지'),
    'kim-sang-hoon':('/assets/images/thumb-prof-kim-sang-hoon.webp','김상훈 교수 소개 썸네일 이미지'),
    'lee-jong-o':('/assets/images/thumb-prof-lee-jong-o.webp','이종오 교수 소개 썸네일 이미지'),
    'sim-seung-a':('/assets/images/thumb-prof-sim-seung-a.webp','심승아 교수 소개 썸네일 이미지'),
}
def link(url,label,external=False):
    if url==PARTNER: url=COUPON;label='엔지니어랩 할인쿠폰 발급 방법';external=False
    if external and 'engineerlab.co.kr' in url: return e(label)
    return f'<a href="{e(url,quote=True)}"'+(' rel="noopener noreferrer" target="_blank"' if external else '')+f'>{e(label)}</a>'
def partner(label=ANCHOR):
    return f'<a class="btn offer-btn" href="{e(PARTNER,quote=True)}" rel="sponsored noopener noreferrer" target="_blank">{e(label)}</a>'
def sources(items):
    return ""
def card(url,title,desc):return f'<a class="card" href="{e(url)}"><strong>{e(title)}</strong><span>{e(desc)}</span></a>'
def cards(*items):return '<div class="cards">'+''.join(card(*x) for x in items)+'</div>'
def p(txt):return '<p>'+e(txt)+'</p>'
def section(heading,*paras,anchor=None):return f'<section'+(f' id="{e(anchor)}"' if anchor else '')+'><h2>'+e(heading)+'</h2>'+''.join(p(t) for t in paras)+'</section>'
def register(path,title,description,body,**kwargs):
    assert path not in PAGES, path
    PAGES[path]=dict(path=path,title=title,description=description,body=body,**kwargs)
def write(path,content):
    file=ROOT/path;file.parent.mkdir(parents=True,exist_ok=True);file.write_text(content,encoding='utf-8')
def readposts():
    posts=[];seen=set()
    for f in sorted((ROOT/'content/posts').glob('*.json')):
        x=json.loads(f.read_text(encoding='utf-8'))
        if x.get('draft',False):continue
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',x['slug']),f
        assert x['slug'] not in seen, f;seen.add(x['slug'])
        for k in ('title','description','category','date','updated','image','image_alt','sections','sources'):assert x.get(k),f'{f}: {k}'
        assert dt.date.fromisoformat(x['updated'])>=dt.date.fromisoformat(x['date'])
        assert x['image'].startswith('/assets/images/') and (ROOT/x['image'].lstrip('/')).is_file(),f
        for src in x['sources']:assert src['url'].startswith('https://'),f
        posts.append(x)
    return sorted(posts,key=lambda x:(x['date'],x['slug']),reverse=True)
POSTS=readposts()
def postslist(posts):
    return '<div class="post-grid">'+''.join(f'<article class="post-card" data-category="{e(x["category"])}"><a class="post-cover" href="/blog/{e(x["slug"])}/"><img src="{e(x["image"])}" alt="{e(x["image_alt"])}" width="1200" height="1200" loading="lazy" decoding="async"></a><div class="post-copy"><div class="tag">{e(x["category"])} <span>·</span> <time datetime="{x["date"]}">{x["date"].replace("-",".")}</time></div><h2><a href="/blog/{e(x["slug"])}/">{e(x["title"])}</a></h2><p>{e(x.get("excerpt",x["description"]))}</p><a class="text-link" href="/blog/{e(x["slug"])}/">자세히 보기 <span aria-hidden="true">↗</span></a></div></article>' for x in posts)+'</div>'
def group_url(g): return '/courses/'+g['slug']+'/'
def faculty_url(f): return '/professors/'+f['slug']+'/'
def course_cards(groups):
    def tile(g):
        variants=[]
        for i,n in enumerate(g['items'],1):
            label=('종합 패스' if '[종합]' in n else '필기 패스' if '[필기]' in n else '실기 패스 (26+27)' if '[실기]' in n else '패키지 상세' if '패키지' in n else '프리패스 상세')
            variants.append(f'<a class="variant-link" href="{group_url(g)}#product-{i}">{e(label)}</a>')
        return f'<article class="catalog-tile"><span class="catalog-category">{e(g["field"])} · {e(g["teachers"])}</span><h3><a href="{group_url(g)}">{e(g["title"])}</a></h3><div class="variant-links">{"".join(variants)}</div><a class="catalog-count" href="{group_url(g)}">강좌 자세히 보기 ↗</a></article>'
    return '<div class="catalog-grid">'+''.join(tile(g) for g in groups)+'</div>'
def faculty_highlights(f):
    return '<ul class="faculty-highlights">'+''.join('<li>'+e(t)+'</li>' for t in f['highlights'])+'</ul><p class="faculty-evidence">'+e(f['metric_note'])+'</p>'
def teacher_cards():
    tabs=[]; panels=[]
    for i,f in enumerate(FACULTY):
        slug=e(f['slug']); name=e(f['name']); field=e(f['field'])
        tabs.append(f'<button type="button" id="faculty-tab-{slug}" role="tab" aria-selected="{str(i==0).lower()}" aria-controls="faculty-panel-{slug}" tabindex="{0 if i==0 else -1}"><span>{field}</span><strong>{name} 교수</strong></button>')
        featured=[g for k in f['featured'] for g in GROUPS if g['slug']==k]
        courses=''.join(f'<li><a href="{group_url(g)}">{e(g["title"])} <span aria-hidden="true">↗</span></a></li>' for g in featured)
        panels.append(f'<section class="faculty-panel" id="faculty-panel-{slug}" aria-labelledby="faculty-tab-{slug}"><figure class="faculty-photo"><img src="{e(f["photo"])}" alt="{name} 교수의 참고 이미지를 바탕으로 AI로 재구성한 프로필" width="800" height="800" loading="lazy" decoding="async"></figure><div class="faculty-copy"><div class="faculty-index">{i+1:02d} / 04 <span>{field}</span></div><p class="faculty-headline">{e(f["headline"])}</p><h3>{name} 교수</h3>{faculty_highlights(f)}<p class="faculty-summary">{e(f["summary"])}</p><div class="faculty-courses"><strong>대표 할인 대상 강좌</strong><ul>{courses}</ul></div><a class="btn faculty-link" href="{faculty_url(f)}">{name} 교수 소개 및 전체 강좌 <span aria-hidden="true">↗</span></a></div></section>')
    return '<div class="faculty-showcase" data-faculty><div class="faculty-tabs" role="tablist" aria-label="교수진 선택" hidden>'+''.join(tabs)+'</div><div class="faculty-panels">'+''.join(panels)+'</div></div>'
def product_list(groups, with_images=False):
    tiles=[]
    for g in groups:
        slug=g['slug']
        image=COURSE_IMAGES.get(slug)
        if slug=='cho-electrician': image=('/assets/images/engineerlab-cho-electrician-2027.webp','2027 조경필 전기기사 패스')
        if slug=='salary-package': image=('/assets/images/engineerlab-salary-package-thumbnail.webp','전기 연봉상승 패키지')
        media=''
        if with_images and image:
            media=f'<a href="{group_url(g)}" aria-label="{e(g["title"])}"><img class="course-thumb" src="{e(image[0])}" alt="{e(image[1])}" width="84" height="84" loading="lazy" decoding="async"></a>'
        heading=f'<h3><a href="{group_url(g)}">{e(g["title"])}</a></h3>'
        if media: heading='<div class="course-card-top">'+media+heading+'</div>'
        variants=''.join(f'<li><a href="{group_url(g)}#product-{i}">{e(n)}</a></li>' for i,n in enumerate(g['items'],1))
        tiles.append(f'<section class="product-group">{heading}<ul>{variants}</ul></section>')
    return '<div class="product-list">'+''.join(tiles)+'</div>'
def claim_jump(label='할인쿠폰 발급 방법'):
    return f'<a class="btn" href="{COUPON}">{e(label)}</a>'
def event_offer():
    if not EVENT_ACTIVE:return ''
    deadline=dt.date.fromisoformat(EVENT['end']); total=EVENT['discount']//10000; extra=total-4; diff=total-S['base_discount']//10000
    return f'<div class="event-box" data-event-end="{EVENT["end"]}"><span class="event-label">{e(EVENT["name"])} · {deadline.month}월 {deadline.day}일까지</span><div><strong>{total}만원</strong> 할인 혜택</div><p>기본 4만원 + 추가 {extra}만원 · 상시 혜택보다 {diff}만원 더 할인</p></div>'
def coupon_box():
    return f'<div class="offer-panel"><div class="offer-eyebrow">상시 제휴 할인 혜택</div><div class="offer-value"><strong>6만원</strong> 할인쿠폰</div><p class="offer-split">기본 4만원 + 추가 2만원</p>{event_offer()}</div>'
CATEGORIES=[('all','전체'),('electrician','전기기사'),('industrial','전기산업기사'),('construction','전기공사기사'),('fire','소방설비기사'),('public','공기업'),('package','통합 과정')]
def group_category(g):
    slug=g['slug']
    return 'package' if slug in ('salary-package','kim-all-pass') else 'electrician' if slug in ('kim-electrician','cho-electrician') else 'industrial' if 'industrial' in slug else 'construction' if 'construction' in slug else 'fire' if 'fire' in slug else 'public'
def home_catalog():
    priority=['kim-electrician','cho-electrician','kim-industrial','cho-industrial','salary-package','kim-all-pass','kim-construction','fire-double','sim-fire-electric','lee-fire-mechanical','public-electric']
    items=[]
    priority += [g['slug'] for g in GROUPS if g['slug'] not in priority]
    for slug in priority:
        g=next((v for v in GROUPS if v['slug']==slug),None)
        if not g:continue
        cat=group_category(g)
        variants=''.join(f'<li><a href="{group_url(g)}#product-{i}">{e(n)}</a></li>' for i,n in enumerate(g['items'],1))
        extra={'cho-industrial':'종합 365일 · 필기 240일 (2026.12.20 확인 기준)','kim-industrial':'종합 270일 · 필기 180일 · 실기 240일 (2026.12.20 확인 기준)','cho-electrician':'종합 730일 · 필기 240일 (2026.12.07 확인 기준)','kim-electrician':'종합 270일 · 필기 180일 (2026.12.07 확인 기준)','salary-package':'전기 자격증 통합 과정 · 1,095일 (2026.12.07 확인 기준)'}.get(slug,'')
        thumb={'cho-industrial':'engineerlab-cho-industrial-2027.webp','kim-industrial':'engineerlab-kim-industrial-2027.webp','kim-electrician':'engineerlab-kim-electrician-2027.webp','cho-electrician':'engineerlab-cho-electrician-2027.webp','salary-package':'engineerlab-salary-package-thumbnail.webp'}.get(slug)
        media=f'<img class="course-thumb" src="/assets/images/{thumb}" alt="{e(g["title"])}" width="1200" height="1200" loading="lazy">' if thumb else ''
        items.append(f'<article class="offer-course" data-course-category="{cat}" id="course-{slug}"><div class="course-card-top">{media}<div><span class="catalog-category">{e(g["field"])} · {e(g["teachers"])}</span><h3><a href="{group_url(g)}">{e(g["title"])}</a></h3></div></div><p>{e(g["guide"])}</p>'+ (f'<p class="course-fact">{e(extra)}</p>' if extra else '')+f'<ul class="course-variants">{variants}</ul><div class="card-actions"><a class="btn secondary-btn" href="{group_url(g)}">강좌 자세히 보기</a><a class="btn" href="{COUPON}">할인받는 방법</a></div></article>')
    return '<div class="course-filters" hidden aria-label="자격증별 강좌 선택">'+''.join(f'<button type="button" data-course-filter="{k}" aria-pressed="{str(k=="all").lower()}">{v}</button>' for k,v in CATEGORIES)+'</div><p id="course-count" class="mini" aria-live="polite"></p><div class="offer-catalog">'+''.join(items)+'</div>'
def faq(q,a):return f'<details><summary>{e(q)}</summary><p>{a}</p></details>'
MAIN_DESC='엔지니어랩 전기기사 인강을 비교해 보세요. 김상훈·조경필 종합·필기·실기 패스의 수강기간과 강좌 구성을 살펴보고, 6만원 할인쿠폰 발급 방법과 사용 조건을 확인하세요.'
def electrician_comparison():
    rows=[('조경필','종합','730일'),('김상훈','종합','270일'),('조경필','필기','240일'),('김상훈','필기','180일'),('조경필','실기','240일'),('김상훈','실기 26+27','240일')]
    table=''.join(f'<tr><th scope="row">{teacher}</th><td>{kind}</td><td>{days}</td></tr>' for teacher,kind,days in rows)
    return f'''<section class="wrap home-section home-comparison" id="electrician-compare"><div class="section-head"><div><h2>김상훈·조경필 전기기사 패스 비교</h2><p>필기부터 시작할지, 실기만 준비할지에 따라 필요한 과정을 골라보세요.</p></div></div><div class="tablewrap"><table aria-label="김상훈·조경필 전기기사 과정별 수강기간 비교"><thead><tr><th scope="col">교수</th><th scope="col">과정</th><th scope="col">표시 수강기간</th></tr></thead><tbody>{table}</tbody></table></div><p class="section-note">수강기간은 2026년 12월 7일 상품 안내 기준입니다. 연장 조건과 실기 전용 과정의 쿠폰 적용 여부는 결제 전에 확인하세요.</p><div class="hero-actions"><a class="btn secondary-btn" href="/courses/electrician/">필기·실기·종합 상세 비교</a>{claim_jump('할인쿠폰 발급 방법')}</div></section>'''

home=f"""<section class="conversion-hero"><div class="wrap conversion-grid"><div class="conversion-copy"><h1>{NAME}</h1><p>김상훈·조경필 전기기사 인강의 필기·실기·종합 과정을 비교하고, 수강신청 전 할인쿠폰 발급 방법을 확인하세요.</p><div class="hero-actions"><a class="btn offer-btn" href="{COUPON}">할인쿠폰 발급 방법</a><a class="btn secondary-btn" href="#eligible">할인 대상 강좌 보기</a></div><p class="affiliate-note">{DISCLOSURE}</p></div><div id="coupon-claim">{coupon_box()}</div></div></section>
{electrician_comparison()}
<section class="wrap quick-section" id="compare"><h2>준비하는 시험에 맞는 인강 찾기</h2><div class="quick-links"><a href="#eligible" data-pick="electrician"><strong>전기기사</strong><span>필기·실기·종합</span></a><a href="#eligible" data-pick="industrial"><strong>전기산업기사</strong><span>필기·종합</span></a><a href="#eligible" data-pick="construction"><strong>전기공사기사</strong><span>공사 분야</span></a><a href="#eligible" data-pick="fire"><strong>소방설비기사</strong><span>전기·기계</span></a><a href="#eligible" data-pick="public"><strong>공기업 전기직</strong><span>전공 대비</span></a><a href="#eligible" data-pick="package"><strong>통합 과정</strong><span>여러 자격증</span></a></div></section>
<section class="catalog-section" id="eligible"><div class="wrap home-section"><div class="section-head"><div><h2>엔지니어랩 할인 대상 강좌</h2><p>교수별 상품 구성과 학습 범위를 비교해 보세요.</p></div><a class="text-link" href="/courses/">전체 상품명 보기</a></div>{home_catalog()}<p class="section-note">상품의 판매 여부와 쿠폰 적용 조건은 변경될 수 있습니다. 결제 전 발급한 쿠폰의 대상 상품을 확인하세요.</p><div class="center-cta">{claim_jump()}</div></div></section>
<section class="wrap home-section" id="study-choice"><div class="section-head"><div><h2>전기기사 필기·실기 인강 선택</h2><p>시험 준비 단계에 따라 필요한 학습 범위가 달라집니다.</p></div></div><div class="choice-grid"><article><h3>전기기사 필기</h3><p>처음 준비하거나 필기 합격이 목표라면 기초이론, 과목별 이론, 기출문제 과정과 수강기간을 비교하세요.</p><a class="text-link" href="#course-kim-electrician">김상훈 필기·종합 과정</a><a class="text-link" href="#course-cho-electrician">조경필 필기·종합 과정</a></article><article><h3>전기기사 실기</h3><p>필기 합격 후 실기 준비를 시작한다면 계산문제, 단답형, 기출 해설 및 모의고사 구성과 시험 회차를 확인하세요. 실기 전용 상품의 할인 적용 여부는 별도로 확인해야 합니다.</p><a class="text-link" href="/courses/electrician/">필기·실기·종합 인강 비교</a></article><article><h3>필기와 실기를 함께 준비</h3><p>필기와 실기 시험을 모두 준비할 때는 종합 과정의 강좌 범위와 수강 종료일, 연장 조건, 교재 비용을 비교하세요.</p><a class="text-link" href="/courses/electrician/">김상훈·조경필 과정 비교</a></article></div></section>
<section class="wrap home-section faculty-area" id="professors"><div class="section-head"><div><h2>엔지니어랩 교수별 인강</h2><p>전기기사·전기산업기사와 소방설비기사의 담당 교수 및 강좌를 확인하세요.</p></div></div>{teacher_cards()}</section>
<section class="wrap home-section" id="conditions"><div class="section-head"><div><h2>인강 결제 전 할인 혜택 확인</h2><p>수강기간, 교재비, 학습 지원 서비스와 쿠폰 적용 여부까지 함께 확인하세요.</p></div></div><div class="conversion-grid checkout-grid"><div>{coupon_box()}</div><div><h3>할인쿠폰부터 발급받으세요</h3><p>제휴 페이지에서 회원가입 또는 로그인 후 특별 할인쿠폰을 발급받고 대상 상품 결제 시 쿠폰을 적용하세요. 쿠폰은 발급일부터 30일 동안 사용 가능하며 상품당 한 장만 적용됩니다. 교재와 오프라인 강좌는 제외됩니다. CBT 모의고사, 학습질문 등의 제공 범위는 강좌별 상세 안내를 확인하세요.</p>{claim_jump('엔지니어랩 할인쿠폰 발급 방법')}</div></div></section>
<section class="wrap home-section faq-section" id="faq"><div class="faq-heading"><h2>자주 묻는 질문</h2></div><div class="faq-list">{faq('엔지니어랩에서는 어떤 인강을 제공하나요?','전기기사, 전기산업기사, 전기공사(산업)기사, 소방설비기사 전기·기계 분야와 공기업 전기직 과정을 비교할 수 있습니다. <a href="#eligible">할인 대상 강좌 보기</a>')}{faq('필기와 실기 인강을 함께 구매할 수 있나요?','종합 과정은 필기와 실기를 함께 준비할 때 비교할 수 있습니다. 제공되는 강좌와 수강기간은 상품별로 확인하세요.')}{faq('엔지니어랩 할인쿠폰은 어떻게 발급받나요?','제휴 페이지에서 회원가입 또는 로그인 후 특별 할인쿠폰을 먼저 발급받으세요. <a href="'+COUPON+'">발급 방법과 사용 조건</a>을 확인할 수 있습니다.')}{faq('쿠폰을 교재비에도 사용할 수 있나요?','교재와 오프라인 강좌는 할인 대상에서 제외되며, 상품당 쿠폰 한 장만 적용됩니다. 중복 적용은 불가합니다.')}{faq('쿠폰은 언제까지 사용할 수 있나요?','발급일부터 30일이며 쿠폰함에 표시된 만료일을 확인하세요.')}</div></section>
<section class="journal-section" id="summary"><div class="wrap home-section"><div class="section-head"><div><h2>전기 자격증 시험과 공부 방법</h2></div><a class="text-link" href="/blog/">전체 글 보기</a></div>{postslist(POSTS[:6])}</div></section><div class="mobile-offer"><div><small>상시 할인 혜택</small><strong>6만원</strong><span data-event-end="{EVENT['end'] if EVENT_ACTIVE else ''}" {'hidden' if not EVENT_ACTIVE else ''}> · 이벤트 {EVENT['discount']//10000}만원</span></div><a class="btn offer-btn" href="{COUPON}">쿠폰 발급 방법</a></div>"""
register('/',NAME,MAIN_DESC,home,kind='home',image='/assets/images/electrician-benefits.webp',image_alt='엔지니어랩 전기기사 인강 상시 6만원 할인 혜택',updated='2026-12-20')
body=f"""
<div class="coupon-start">{coupon_box()}<a class="text-link coupon-jump" href="#common-guide">할인쿠폰 받는 방법 확인 ↓</a></div>
<section class="coupon-guide-intro" id="common-guide"><h2>엔지니어랩 할인쿠폰 받는 방법</h2><p>수강 신청 전에 할인쿠폰부터 발급받으세요. 기존 회원과 신규 회원 모두 전용 할인쿠폰 페이지에서 발급 절차를 시작할 수 있습니다.</p><div class="guide-quick-links"><a href="#guide-common">공통 절차</a><a href="#guide-existing">기존 회원</a><a href="#guide-new">신규 회원</a><a href="#guide-check">쿠폰 확인</a></div></section>
<section id="guide-common"><div class="section-head"><div><h2>공통 절차</h2><p>전용 할인쿠폰 페이지 접속부터 로그인 또는 회원가입 선택까지 먼저 진행하세요.</p></div></div><div class="guide-grid guide-grid-three"><figure class="guide-card"><img src="/assets/images/coupon-step-01-start.webp" alt="전용 할인쿠폰 페이지에서 특별 할인쿠폰 즉시 받기 버튼을 선택하는 화면 예시" width="1200" height="1500" loading="lazy" decoding="async"><figcaption><strong>01.</strong> 전용 할인쿠폰 페이지에서 특별 할인쿠폰 받기를 시작합니다.</figcaption></figure><figure class="guide-card"><img src="/assets/images/coupon-step-02-login-popup.webp" alt="로그인 후 이용이 가능하다는 안내창에서 확인을 누르는 화면 예시" width="1200" height="1100" loading="lazy" decoding="async"><figcaption><strong>02.</strong> 로그인 안내창이 나타나면 확인을 누르세요.</figcaption></figure><figure class="guide-card"><img src="/assets/images/coupon-step-03-login-or-signup.webp" alt="엔지니어랩 로그인 화면에서 기존 회원은 로그인, 신규 회원은 회원가입을 선택하는 예시" width="1200" height="1300" loading="lazy" decoding="async"><figcaption><strong>03.</strong> 기존 회원은 로그인, 신규 회원은 회원가입으로 진행합니다.</figcaption></figure></div></section>
<section id="guide-existing"><div class="section-head"><div><h2>기존 회원이라면</h2><p>로그인한 뒤 다시 전용 할인쿠폰 페이지로 돌아와 쿠폰 받기 버튼을 누르세요.</p></div></div><div class="guide-single"><figure class="guide-card guide-card-wide"><img src="/assets/images/coupon-step-04-existing-member.webp" alt="기존 회원이 로그인 후 다시 특별 할인쿠폰 즉시 받기 버튼을 누르는 화면 예시" width="1200" height="1180" loading="lazy" decoding="async"><figcaption><strong>04.</strong> 기존 회원은 로그인 후 다시 쿠폰 받기 버튼을 눌러 발급을 진행합니다.</figcaption></figure></div></section>
<section id="guide-new"><div class="section-head"><div><h2>신규 회원이라면</h2><p>약관 동의, 휴대전화 본인인증, 계정 정보 입력까지 순서대로 가입을 완료하세요.</p></div></div><div class="guide-grid guide-grid-two"><figure class="guide-card"><img src="/assets/images/coupon-step-05-terms.webp" alt="회원가입 화면에서 필수 약관에 동의하고 다음을 누르는 예시" width="1200" height="1190" loading="lazy" decoding="async"><figcaption><strong>05.</strong> 필수 약관에 동의하고 다음을 누릅니다.</figcaption></figure><figure class="guide-card"><img src="/assets/images/coupon-step-06-verify.webp" alt="회원가입 본인인증 화면에서 휴대전화 본인인증을 진행하는 예시" width="1200" height="1110" loading="lazy" decoding="async"><figcaption><strong>06.</strong> 본인 명의 휴대전화로 본인인증을 진행합니다.</figcaption></figure><figure class="guide-card"><img src="/assets/images/coupon-step-07-account-info.webp" alt="회원가입 정보 입력 화면에서 아이디와 비밀번호 등 계정 정보를 입력하는 예시" width="1200" height="1360" loading="lazy" decoding="async"><figcaption><strong>07.</strong> 계정 정보를 입력하고 가입하기를 누릅니다.</figcaption></figure><figure class="guide-card"><img src="/assets/images/coupon-step-08-issued.webp" alt="회원가입 완료 후 할인쿠폰이 지급되었다는 안내 화면 예시" width="1200" height="1100" loading="lazy" decoding="async"><figcaption><strong>08.</strong> 가입이 끝나면 쿠폰 지급 안내를 확인하세요.</figcaption></figure></div><p class="section-note">회원가입 이후에는 쿠폰 지급 안내에 따라 마이페이지에서 발급된 쿠폰을 확인할 수 있습니다.</p></section>
<section id="guide-check"><div class="section-head"><div><h2>발급된 쿠폰 확인</h2><p>회원 구분과 관계없이 마이페이지의 쿠폰 메뉴에서 보유쿠폰과 사용 조건을 확인할 수 있습니다.</p></div></div><div class="guide-grid guide-grid-three"><figure class="guide-card"><img src="/assets/images/coupon-step-09-open-menu.webp" alt="엔지니어랩 화면 오른쪽 위 전체메뉴를 여는 예시" width="1200" height="1030" loading="lazy" decoding="async"><figcaption><strong>09.</strong> 오른쪽 위 전체메뉴를 열어주세요.</figcaption></figure><figure class="guide-card"><img src="/assets/images/coupon-step-10-open-coupon-menu.webp" alt="전체메뉴에서 마이페이지와 쿠폰 메뉴를 선택하는 예시" width="1200" height="1160" loading="lazy" decoding="async"><figcaption><strong>10.</strong> 마이페이지를 연 뒤 쿠폰 메뉴를 선택합니다.</figcaption></figure><figure class="guide-card"><img src="/assets/images/coupon-step-11-check-coupon.webp" alt="보유쿠폰 화면에서 6만원 할인쿠폰과 사용 조건을 확인하는 예시" width="1200" height="1280" loading="lazy" decoding="async"><figcaption><strong>11.</strong> 보유쿠폰에서 할인 금액과 사용 조건을 확인하세요.</figcaption></figure></div><p class="section-note">상시 할인쿠폰 예시 화면입니다. 실제 발급 금액과 이벤트 적용 여부는 쿠폰함에 표시된 내용을 기준으로 확인하세요.</p></section>
<section class="coupon-event-banner" data-event-end="{EVENT['end'] if EVENT_ACTIVE else ''}" {'hidden' if not EVENT_ACTIVE else ''}><h2>이벤트 중이라면 추가 혜택도 확인하세요</h2><figure class="guide-banner"><img src="/assets/images/coupon-step-12-event-banner.webp" alt="2026년 12월 27일까지 크리스마스 특별 이벤트 9만원 할인쿠폰을 안내하는 배너" width="1200" height="570" loading="lazy" decoding="async"><figcaption>이벤트 기간에만 발급 가능한 추가 혜택 예시입니다.</figcaption></figure></section>
<div class="claim-box" id="coupon-claim"><figure class="guide-banner guide-banner-cta"><img src="/assets/images/coupon-step-13-go-banner.webp" alt="전용 할인쿠폰 페이지로 지금 바로 이동하라는 안내 배너" width="1200" height="759" loading="lazy" decoding="async"></figure><p><strong>강좌를 둘러보기 전에 쿠폰을 먼저 발급받으세요.</strong> 제휴 페이지에서 다른 메뉴로 이동하면 일반 홈페이지로 연결될 수 있으므로, 먼저 할인쿠폰을 발급받은 뒤 상품을 비교하는 것이 좋습니다.</p><p class="affiliate-note">{DISCLOSURE}</p>{partner()}</div>
<section><h2>할인쿠폰 사용 조건</h2><div class="tablewrap"><table><thead><tr><th>항목</th><th>이용 조건</th></tr></thead><tbody><tr><th>상시 할인 금액</th><td>6만원 (기본 4만원 + 추가 2만원)</td></tr><tr><th>이벤트 혜택</th><td>12월 27일까지는 9만원 (기본 4만원 + 추가 5만원)</td></tr><tr><th>유효기간</th><td>발급일부터 30일</td></tr><tr><th>적용 방식</th><td>상품당 쿠폰 한 장, 중복 사용 불가</td></tr><tr><th>제외 대상</th><td>교재 및 오프라인 강좌</td></tr></tbody></table></div><p>실제 발급 금액, 만료일, 적용 대상은 쿠폰함 및 결제 화면의 안내를 기준으로 확인하세요.</p><a class="text-link" href="/#eligible">할인 대상 강좌 전체 보기</a></section>
<section id="coupon-validity"><h2>쿠폰 유효기간 확인</h2><p>발급일부터 30일간 사용할 수 있습니다. 수강기간과 쿠폰 유효기간은 다르므로 구매 일정에 맞춰 발급받고 만료 전에 결제하세요.</p></section>
<section id="coupon-expired"><h2>할인쿠폰이 적용되지 않는다면</h2><p>로그인 계정, 발급 여부, 만료일, 대상 상품 및 중복 할인 제한을 확인하세요. 만료 후 재발급이나 이미 결제한 상품의 소급 할인은 보장되지 않으므로 엔지니어랩 고객센터에서 계정별 조건을 확인하세요.</p></section>
<div class="faq-list">{faq('회원가입할 때 시크릿코드를 입력해야 하나요?','회원가입 화면의 시크릿코드 입력란은 없어졌습니다. 제휴 페이지에서 회원가입 또는 로그인 후 특별 할인쿠폰을 발급받으세요.')}{faq('기본 할인과 추가 할인은 따로 적용하나요?','기본 할인과 제휴 추가 할인은 합산된 쿠폰 한 장으로 발급됩니다. 실제 발급 금액은 쿠폰함을 확인하세요.')}{faq('기존 회원도 6만원 할인쿠폰을 받을 수 있나요?','기존 회원도 로그인 후 특별 할인쿠폰 받기 버튼을 선택해 발급 가능 여부를 확인할 수 있습니다. 다만 계정별 쿠폰 상태와 이벤트 혜택은 실제 쿠폰함 안내를 기준으로 확인하세요.')}</div><div class="center-cta"><a class="btn" href="#coupon-claim">할인쿠폰 발급하기</a></div>
"""
register(COUPON,'엔지니어랩 할인쿠폰','엔지니어랩 할인쿠폰 상시 6만원 할인 혜택과 발급 방법. 제휴 페이지에서 회원가입 또는 로그인한 뒤 쿠폰을 발급받고 할인 대상 강좌, 30일 유효기간 및 결제 조건을 확인하세요.',body,updated=DATE,image='/assets/images/coupon-benefits.webp',image_alt='엔지니어랩 할인쿠폰 6만원 발급 안내')
body='<p class="intro">제휴 페이지에서 발급한 할인쿠폰을 사용할 수 있는 전기·소방·공기업 대상 상품을 교수와 시험 종목별로 확인하세요. 상품의 종합·필기·실기 구분에 따라 필요한 강좌를 선택할 수 있습니다.</p>'+teacher_cards()+'<h2>할인 대상 상품 21개</h2>'+product_list(GROUPS,with_images=True)+p('결제 전 쿠폰 발급 페이지의 대상상품 보기에서 최신 적용 상품을 확인하세요.')+claim_jump()+cards(('/courses/electrician/','전기기사 인강 선택 안내','필기·실기 및 교수 비교'),('/coupon/how-to-use/','엔지니어랩 할인쿠폰','발급과 결제 적용 조건'))
register('/courses/','엔지니어랩 할인 대상 강좌','전기·소방·공기업 할인 대상 상품 21개를 교수진과 시험 종목별로 확인하세요. 종합·필기·실기 과정과 패키지를 비교할 수 있습니다.',body,updated=DATE,image='/assets/images/courses-catalog-thumbnail.webp',image_alt='엔지니어랩 할인 대상 강좌를 소개하는 썸네일 이미지')
for f in FACULTY:
    related=[g for g in GROUPS if f['name'] in g['teachers']]
    body=f'<div class="faculty-profile"><figure class="faculty-profile-photo"><img src="{e(f["photo"])}" alt="{e(f["name"])} 교수의 참고 이미지를 바탕으로 AI로 재구성한 프로필" width="800" height="800" decoding="async"></figure><div><span class="kicker">{e(f["field"])}</span><h2>{e(f["headline"])}</h2>{faculty_highlights(f)}</div></div><p class="intro">'+e(f['guide'])+'</p><h2>'+e(f['name'])+' 교수 할인 대상 강좌</h2>'+product_list(related)+section('강좌 선택 전에 확인할 사항','맛보기 강의와 실제 제공 강의 목록을 확인하고 학습 단계에 맞는 상품을 선택하세요. 수강기간, 교재, 질문 지원과 연장 조건은 실제 상품 안내를 기준으로 비교할 수 있습니다.')+claim_jump()+cards(('/courses/','전체 할인 대상 상품','다른 교수·종목 강좌'),('/coupon/how-to-use/','엔지니어랩 할인쿠폰','사용 조건 및 유효기간'))
    thumb,thumb_alt=FACULTY_IMAGES[f['slug']]
    register(faculty_url(f),'엔지니어랩 '+f['name']+' 교수',f['name']+' 교수의 '+f['field']+' 담당 분야와 할인 대상 강좌를 확인하세요. '+f['guide'],body,updated=DATE,category=f['field'],image=thumb,image_alt=thumb_alt)
for g in GROUPS:
    items=''.join(f'<li id="product-{i}"><strong>{e(n)}</strong></li>' for i,n in enumerate(g['items'],1))
    related=[f for f in FACULTY if f['name'] in g['teachers']]
    body='<p class="intro">'+e(g['guide'])+'</p><section><h2>할인 적용 대상 상품명</h2><ul class="detail-products">'+items+'</ul></section>'+section('수강신청 전 비교할 항목','제공되는 필기·실기 강좌, 실제 수강 종료일, 교재 별도 구매 비용 및 연장 조건을 확인하세요. 상품명에 종합 또는 필기가 표시되더라도 상세 구성은 상품 안내를 기준으로 확인해야 합니다.','제휴 할인은 대상 상품에 적용되는 6만원 쿠폰입니다. 상품의 현재 판매 여부와 결제 시 적용 가능 여부는 제휴 페이지에서 확인할 수 있습니다.')+(' <h2>담당 교수 안내</h2>'+cards(*[(faculty_url(f),f['name']+' 교수',f['field']) for f in related]) if related else '')+claim_jump()+cards(('/courses/','다른 할인 대상 강좌','전체 상품 목록'),('/coupon/how-to-use/','엔지니어랩 할인쿠폰','발급 및 사용 조건'))
    extra={}
    if g['slug'] in COURSE_IMAGES: extra=dict(image=COURSE_IMAGES[g['slug']][0],image_alt=COURSE_IMAGES[g['slug']][1])
    register(group_url(g),'엔지니어랩 '+g['title'],g['title']+' 할인 대상 상품과 수강 선택 기준을 안내합니다. '+g['guide'],body,updated=DATE,category=g['field'],**extra)
# Preserve the independently edited course page from its durable JSON source.
_salary_path=ROOT/'content/salary-package.json'
if _salary_path.is_file():
    _salary=json.loads(_salary_path.read_text(encoding='utf-8'))
    PAGES['/courses/salary-package/'].update(title=_salary['title'],description=_salary['description'],body=_salary['body'],updated=_salary['updated'],image=_salary['image'],image_alt=_salary['image_alt'])
# Independently maintained Cho industrial electrician course detail.
_cho_industrial=json.loads((ROOT/'content/cho-industrial.json').read_text(encoding='utf-8'))
assert (ROOT/_cho_industrial['image'].lstrip('/')).is_file()
PAGES['/courses/cho-industrial/'].update(**{k:_cho_industrial[k] for k in ('title','description','body','updated','image','image_alt','category','course_items','instructor')})
# Independently maintained Kim industrial electrician course detail.
_industrial=json.loads((ROOT/'content/kim-industrial.json').read_text(encoding='utf-8'))
assert (ROOT/_industrial['image'].lstrip('/')).is_file()
PAGES['/courses/kim-industrial/'].update(**{k:_industrial[k] for k in ('title','description','body','updated','image','image_alt','category','course_items','instructor')})
# Independently maintained Kim electrician course detail.
_kim=json.loads((ROOT/'content/kim-electrician.json').read_text(encoding='utf-8'))
assert (ROOT/_kim['image'].lstrip('/')).is_file()
PAGES['/courses/kim-electrician/'].update(**{k:_kim[k] for k in ('title','description','body','updated','image','image_alt','category','course_items','instructor')})
# Independently maintained Cho electrician course detail.
_cho=json.loads((ROOT/'content/cho-electrician.json').read_text(encoding='utf-8'))
assert (ROOT/_cho['image'].lstrip('/')).is_file()
PAGES['/courses/cho-electrician/'].update(**{k:_cho[k] for k in ('title','description','body','updated','image','image_alt','category','course_items')})
# Independently maintained electric-engineer comparison hub.
_electrician=json.loads((ROOT/'content/electrician-comparison.json').read_text(encoding='utf-8'))
assert (ROOT/_electrician['image'].lstrip('/')).is_file()
register('/courses/electrician/',_electrician['title'],_electrician['description'],_electrician['body'],updated=_electrician['updated'],image=_electrician['image'],image_alt=_electrician['image_alt'],category=_electrician['category'])
# Blog listing and independently crawlable article HTML.
register('/blog/','자격증 정보 게시판','전기·소방 자격증, 수강신청, 교육비 절약과 취업 준비에 관한 정보 글을 최신 발행 순서로 확인할 수 있습니다.','<p class="intro">전기·소방 자격증 시험 준비, 강좌 선택과 교육비 절약에 관한 최신 정보를 확인하세요.</p>'+postslist(POSTS),kind='collection',updated=max([DATE]+[x['updated'] for x in POSTS]),image='/assets/images/blog-board-thumbnail.webp',image_alt='엔지니어랩 자격증 정보 게시판을 소개하는 썸네일 이미지')
def post_section(y):
    if not y.get('links') and not y.get('faq'):
        return section(y['heading'],*y['paragraphs'])
    paras=[e(t) for t in y['paragraphs']]
    for item in y.get('links',[]):
        url=PARTNER if item['url']=='partner' else item['url']
        assert url==PARTNER or (url.startswith('/') and (ROOT/(url.lstrip('/')+'index.html')).is_file()), url
        anchor=item['anchor']; escaped=e(anchor)
        assert sum(t.count(escaped) for t in paras)==1, anchor
        paras=[t.replace(escaped,link(url,anchor,url==PARTNER),1) if escaped in t else t for t in paras]
    if y.get('faq'):
        questions=[]
        for t in paras:
            q,a=t.split('? ',1)
            questions.append('<details><summary>'+q+'?</summary><p>'+a+'</p></details>')
        return '<section class="faq-section"><h2>'+e(y['heading'])+'</h2><div class="faq-list">'+''.join(questions)+'</div></section>'
    return '<section><h2>'+e(y['heading'])+'</h2>'+''.join('<p>'+t+'</p>' for t in paras)+'</section>'
for x in POSTS:
    article='<p class="intro">'+e(x.get('intro',x['description']))+'</p>'+''.join(post_section(y) for y in x['sections'])+sources(x['sources'])
    body='<figure class="article-figure"><img class="article-image" src="'+e(x['image'])+'" alt="'+e(x['image_alt'])+'" width="1200" height="1200" decoding="async"><figcaption>게시글 내용 이해를 돕기 위한 이미지</figcaption></figure>'+article+cards((COUPON,'할인쿠폰 발급 방법','신규·기존 회원 쿠폰 발급'),('/blog/','전체 게시글','다른 자격증 정보 확인'))
    register('/blog/'+x['slug']+'/',x['title'],x['description'],body,kind='article',date=x['date'],updated=x['updated'],category=x['category'],image=x['image'],image_alt=x['image_alt'],rss_body=article)
# Real, modest operational disclosures; no fabricated contact or credentials.
trust={
'/about/':('사이트 소개','전기·소방 자격증 인강과 할인쿠폰 정보를 제공합니다.','엔지니어랩에서 제공하는 제휴 쿠폰의 발급 방법과 사용 조건을 안내하며, 전기·소방 자격증을 준비하는 분들이 수강 과정을 비교할 수 있도록 정보를 정리합니다.','회원가입, 결제 및 학습 문의는 엔지니어랩에서 진행합니다. 쿠폰 발급과 수강신청은 엔지니어랩에서 진행됩니다.'),
'/editorial-policy/':('콘텐츠 작성 기준','자격증 시험과 강좌 정보를 확인할 수 있는 참고 자료를 함께 제공합니다.','자격증 시험 정보는 큐넷 등 공식 시행기관의 안내를 기준으로 작성합니다. 교수진의 경력과 강의 특징, 수강 과정은 엔지니어랩의 강좌 정보를 바탕으로 안내합니다. 교수진 소개 이미지는 실제 촬영 사진이 아닌 안내용 이미지입니다.','시험 일정과 상품 조건은 달라질 수 있으므로 실제 응시 및 결제 전 해당 기관의 최신 안내를 확인하세요.'),
'/corrections/':('정보 수정 안내','시험 일정과 강좌 및 쿠폰 조건은 변경될 수 있습니다.','공식 정보 변경이 확인되면 관련 내용을 갱신합니다. 게시글의 최종 수정일을 확인할 수 있습니다.','실제 응시자격과 시험 일정은 시행기관, 쿠폰 발급 및 결제 조건은 엔지니어랩의 최신 안내가 우선합니다.'),
'/affiliate-disclosure/':('제휴 관계 안내','엔지니어랩 제휴 할인 혜택과 쿠폰 발급 방법을 안내합니다.','제휴 링크를 통한 가입이나 구매에 따라 운영자에게 경제적 혜택이 발생할 수 있습니다.','쿠폰의 적용 대상, 사용기간 및 결제 조건은 엔지니어랩의 공식 안내를 따릅니다.'),
'/terms/':('이용 안내','자격증과 강좌를 알아볼 때 참고할 수 있는 정보를 제공합니다.','자격증 응시자격과 시험일정은 공식 시행기관의 안내를 확인하세요.','교육 상품의 결제, 환불, 수강 연장과 쿠폰 발급은 해당 교육기관에서 진행합니다.'),
}
for path,(title,desc,a,b) in trust.items():
    body='<p class="intro">'+e(desc)+'</p>'+p(a)+p(b)
    register(path,title,desc,body,updated=DATE)

def render(x):
    x=dict(x); x['body']=re.sub(r'<section class="source">.*?</section>', '', x['body'], flags=re.S)
    path=x['path']; url=BASE+path; kind=x.get('kind','page'); title=x['title']; desc=x['description']; full=HOME_TITLE if kind=='home' else ('엔지니어랩 할인쿠폰 - 6만원 할인 혜택 및 발급 방법' if path==COUPON else title if title.startswith(NAME) else title+' | '+NAME)
    graph=[{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':NAME,'inLanguage':'ko-KR','publisher':{'@id':BASE+'/#publisher'}},{'@type':'Organization','@id':BASE+'/#publisher','name':NAME,'url':BASE+'/','logo':BASE+'/assets/images/engineerlab-secret-code-logo.svg','description':'전기·소방 자격증 인강 및 할인쿠폰 정보'}]
    page={'@type':'CollectionPage' if kind=='collection' else 'WebPage','@id':url+'#webpage','url':url,'name':title,'description':desc,'isPartOf':{'@id':BASE+'/#website'},'inLanguage':'ko-KR','dateModified':x['updated']}
    if x.get('image'):page['primaryImageOfPage']={'@type':'ImageObject','url':BASE+x['image'],'width':1200,'height':1200}
    graph.append(page)
    crumbs=[('홈','/')]
    if kind=='article':crumbs.append(('자격증 정보 게시판','/blog/'))
    if path!='/':crumbs.append((title,path))
    if len(crumbs)>1:graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':t,'item':BASE+u} for i,(t,u) in enumerate(crumbs,1)]})
    if kind=='article':graph.append({'@type':'BlogPosting','@id':url+'#article','headline':title,'description':desc,'datePublished':x['date'],'dateModified':x['updated'],'image':BASE+x['image'],'author':{'@id':BASE+'/#publisher'},'publisher':{'@id':BASE+'/#publisher'},'mainEntityOfPage':{'@id':url+'#webpage'},'inLanguage':'ko-KR','articleSection':x['category']})
    if x.get('course_items'):
        graph.append({'@type':'ItemList','@id':url+'#courses','name':title,'itemListElement':[{'@type':'ListItem','position':i,'item':{'@type':'Course','name':item['name'],'url':BASE+path+'#product-'+str(i),'description':item['description'],'provider':{'@type':'Organization','name':'엔지니어랩','url':'https://www.engineerlab.co.kr/'},'hasCourseInstance':{'@type':'CourseInstance','courseMode':'Online','instructor':{'@type':'Person','name':x.get('instructor','조경필')}}}} for i,item in enumerate(x['course_items'],1)]})
    data=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<','\\u003c')
    meta=lambda n,v:f'<meta name="{n}" content="{e(v,quote=True)}">'
    prop=lambda n,v:f'<meta property="{n}" content="{e(v,quote=True)}">'
    head=''.join([meta('description',desc),meta('robots','index,follow,max-image-preview:large'),meta('application-name',NAME),meta('apple-mobile-web-app-title',NAME),meta('theme-color','#14263d'),prop('og:site_name',NAME),prop('og:title',full),prop('og:description',desc),prop('og:url',url),prop('og:type','article' if kind=='article' else 'website'),prop('og:locale','ko_KR'),meta('twitter:card','summary_large_image' if x.get('image') else 'summary'),meta('twitter:title',full),meta('twitter:description',desc)])
    if x.get('image'):head+=prop('og:image',BASE+x['image'])+prop('og:image:type','image/webp' if x['image'].endswith('.webp') else 'image/png')+prop('og:image:width','1200')+prop('og:image:height','1200')+prop('og:image:alt',x['image_alt'])+meta('twitter:image',BASE+x['image'])
    if path=='/courses/salary-package/':
        tw=meta('twitter:card','summary_large_image')+meta('twitter:title',full)+meta('twitter:description',desc)
        head=head.replace(tw,'').replace(meta('twitter:image',BASE+x['image']),tw+meta('twitter:image',BASE+x['image'])+meta('twitter:image:alt',x['image_alt']))
    if kind=='article':head+=prop('article:published_time',x['date'])+prop('article:modified_time',x['updated'])
    if path=='/':head+=meta('naver-site-verification',S['naver_verification'])+meta('google-site-verification',S['google_verification'])
    nav=''.join(f'<a href="{u}"'+(' aria-current="page"' if path==u else '')+f'>{e(t)}</a>' for u,t in NAV)
    footer=''.join(link(u,t) for u,t in FOOT)+link('/sitemap.xml','사이트맵')+link('/rss.xml','RSS')
    crumb=' / '.join(link(u,t) if i<len(crumbs)-1 else e(t) for i,(t,u) in enumerate(crumbs))
    date=(f'작성일 <time datetime="{x["date"]}">{x["date"]}</time> · ' if x.get('date') else '')+f'최종 수정일 <time datetime="{x["updated"]}">{x["updated"]}</time>'
    side=''
    header_cta=f'<a class="btn header-cta" href="{"#coupon-claim" if path==COUPON else COUPON}">쿠폰 발급 방법</a>'
    header=f'''<header class="header"><div class="wrap header-inner"><a class="brand" href="/"><img src="/assets/images/engineerlab-secret-code-logo.svg" alt="" width="40" height="40"><span><strong>{e(NAME)}</strong><small>자격증 강좌와 할인쿠폰</small></span></a><nav class="nav" aria-label="주 메뉴">{nav}</nav>{header_cta}</div></header>'''
    foot=f'''<footer class="footer"><div class="wrap footer-grid"><div><a class="footer-brand" href="/">{e(NAME)}</a><p>전기·소방·공기업 수강 정보</p><p>© {e(NAME)}</p></div><nav aria-label="사이트 운영 안내">{footer}</nav></div></footer>'''
    if kind=='home': main=f'<main id="main" class="home">{x["body"]}</main>'
    else:
        category=f'<span class="kicker">{e(x.get("category") or ("자격증 정보" if kind=="collection" else "이용 안내" if path in dict(FOOT) else "수강 가이드"))}</span>'
        headline=f'<div class="page-heading"><nav class="crumb" aria-label="현재 위치">{crumb}</nav>{category}<h1>{e(title)}</h1><div class="meta">{date} · {e(NAME)}</div></div>'
        if path not in dict(FOOT) and path!=COUPON:
            headline+=f'<p class="affiliate-note page-disclosure">{DISCLOSURE} <a href="/affiliate-disclosure/">안내</a></p>'
        if kind=='collection':
            cats=sorted(set(y['category'] for y in POSTS)); filters='<div class="filter-bar" hidden><div class="filter-buttons"><button type="button" data-filter="all" aria-pressed="true">전체</button>'+''.join(f'<button type="button" data-filter="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in cats)+'</div><label class="search-label"><span class="sr-only">게시글 검색</span><input type="search" id="post-search" placeholder="게시글 검색"></label></div><p id="post-empty" hidden>해당 조건의 게시글이 없습니다.</p>'
            intro, grid=x['body'].split('<div class="post-grid">',1)
            main=f'<main id="main" class="wrap listing">{headline}{intro}{filters}<div class="post-grid">{grid}</main>'
        elif path=='/courses/':
            main=f'<main id="main" class="wrap content-page course-page">{headline}<article class="reading-body">{x["body"]}</article></main>'
        else:
            cover=''
            relevant='' if path in dict(FOOT) or path==COUPON else f'<div class="related-offer"><span class="kicker">파트너 전용 할인</span><h2>엔지니어랩 6만원 할인쿠폰</h2><p>기본 4만원에 제휴 추가 할인 2만원이 더해집니다.</p>{claim_jump()}</div>'
            main=f'<main id="main" class="wrap content-page">{headline}<article class="reading-body">{cover}{x["body"]}</article>{relevant}</main>'
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(full)}</title>{head}<link rel="canonical" href="{e(url)}"><link rel="icon" href="/engineerlab-secret-code-favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="/assets/images/engineerlab-secret-code-logo.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><link rel="alternate" type="application/rss+xml" title="{e(NAME)}" href="/rss.xml"><link rel="stylesheet" href="/assets/css/renewal-v8.css"><script type="application/ld+json">{data}</script><script src="/assets/js/site-v7.js" defer></script></head><body><a class="skip" href="#main">본문 바로가기</a>{header}{main}{foot}</body></html>'''

for path,x in PAGES.items():write(path.lstrip('/')+'index.html',render(x))
# Retired article: permanent client-side redirect for GitHub Pages.
write('blog/coupon-expiration-check/index.html','<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>엔지니어랩 할인쿠폰 안내로 이동</title><link rel="canonical" href="https://license-coupon-guide.github.io/coupon/how-to-use/"><meta http-equiv="refresh" content="0; url=https://license-coupon-guide.github.io/coupon/how-to-use/"></head><body><p>쿠폰 유효기간 안내가 통합되었습니다. <a href="/coupon/how-to-use/">엔지니어랩 할인쿠폰 안내로 이동</a></p></body></html>')
# Canonical XML feeds, latest 50 published posts with full substantive body.
ET.register_namespace('', 'http://www.sitemaps.org/schemas/sitemap/0.9')
ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
sm=ET.Element(ns+'urlset')
for path,x in sorted(PAGES.items()):
    u=ET.SubElement(sm,ns+'url');ET.SubElement(u,ns+'loc').text=BASE+path;ET.SubElement(u,ns+'lastmod').text=x['updated']
ET.indent(sm);write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(sm,encoding='unicode'))
ET.register_namespace('atom','http://www.w3.org/2005/Atom');ET.register_namespace('content','http://purl.org/rss/1.0/modules/content/')
rss=ET.Element('rss',version='2.0');ch=ET.SubElement(rss,'channel')
for k,v in [('title',NAME),('link',BASE+'/blog/'),('description','자격증 및 수강 정보 게시글'),('language','ko')]:ET.SubElement(ch,k).text=v
ET.SubElement(ch,'{http://www.w3.org/2005/Atom}link',href=BASE+'/rss.xml',rel='self',type='application/rss+xml')
def rssdate(day):return format_datetime(dt.datetime.combine(dt.date.fromisoformat(day),dt.time(0),dt.timezone(dt.timedelta(hours=9))))
if POSTS:ET.SubElement(ch,'lastBuildDate').text=rssdate(max(x['updated'] for x in POSTS))
for x in sorted(POSTS,key=lambda x:(x['updated'],x['date'],x['slug']),reverse=True)[:50]:
    path='/blog/'+x['slug']+'/';item=ET.SubElement(ch,'item');url=BASE+path
    for k,v in [('title',x['title']),('link',url),('guid',url),('pubDate',rssdate(x['date'])),('category',x['category']),('description',PAGES[path]['rss_body'])]:ET.SubElement(item,k).text=v
    ET.SubElement(item,'{http://purl.org/rss/1.0/modules/content/}encoded').text=PAGES[path]['rss_body']
ET.indent(rss);write('rss.xml','<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(rss,encoding='unicode'))
write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n')
write('site.webmanifest',json.dumps({'name':NAME,'short_name':NAME,'start_url':'/','display':'standalone','background_color':'#ffffff','theme_color':'#14263d','icons':[{'src':'/assets/images/engineerlab-secret-code-icon-192.png','sizes':'192x192','type':'image/png'},{'src':'/assets/images/engineerlab-secret-code-icon-512.png','sizes':'512x512','type':'image/png'}]},ensure_ascii=False,indent=2))
write('404.html','<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>페이지를 찾을 수 없습니다</title><link rel="stylesheet" href="/assets/css/renewal-v8.css"></head><body><main class="wrap"><div class="not-found"><h1>페이지를 찾을 수 없습니다</h1><p>주소를 확인하거나 아래 메뉴를 이용하세요.</p><p><a href="/">홈으로 이동</a> · <a href="/blog/">게시판 보기</a></p></div></main></body></html>')
print(f'Generated {len(PAGES)} canonical pages, {len(POSTS)} blog posts, sitemap.xml, rss.xml.')
