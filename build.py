from pathlib import Path
from html import escape as e
import json, re, datetime as dt
from email.utils import format_datetime
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parent
S=json.loads((ROOT/'content/site.json').read_text(encoding='utf-8'))
NAME=S['name']; BASE=S['url'].rstrip('/'); DATE=S['updated']; PARTNER=S['partner']; SOURCE=S['source']
NAV=[('/','시크릿코드'),('/coupon/how-to-use/','엔지니어랩 할인쿠폰'),('/courses/','강좌 안내'),('/blog/','자격증 정보 게시판')]
FOOT=[('/about/','사이트 소개'),('/editorial-policy/','콘텐츠 작성 기준'),('/corrections/','정보 수정 안내'),('/affiliate-disclosure/','제휴 안내'),('/terms/','이용 안내')]
PAGES={}
ANCHOR='엔지니어랩 시크릿코드 - e7288 할인쿠폰'
DISCLOSURE='제휴 광고 · 가입·구매 시 운영자가 경제적 대가를 받을 수 있습니다.'
CATALOG=json.loads((ROOT/'content/catalog.json').read_text(encoding='utf-8'))
GROUPS=CATALOG['groups']; FACULTY=CATALOG['faculty']
def link(url,label,external=False):
    if url==PARTNER: label=ANCHOR
    return f'<a href="{e(url,quote=True)}"'+(' rel="'+('sponsored ' if 'partnerID=e7288' in url else '')+'noopener noreferrer" target="_blank"' if external else '')+f'>{e(label)}</a>'
def partner(label=ANCHOR):
    label=ANCHOR
    return f'<a class="btn" href="{e(PARTNER,quote=True)}" rel="sponsored noopener noreferrer" target="_blank">{e(label)}</a>'
def sources(items):
    return '<section class="source"><h2>참고 자료</h2><ul>'+''.join('<li>'+link(x['url'],x['label'],True)+'</li>' for x in items)+'</ul></section>' if items else ''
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
def product_list(groups):
    return '<div class="product-list">'+''.join(f'<section class="product-group"><h3><a href="{group_url(g)}">{e(g["title"])}</a></h3><ul>'+''.join(f'<li><a href="{group_url(g)}#product-{i}">{e(n)}</a></li>' for i,n in enumerate(g['items'],1))+'</ul></section>' for g in groups)+'</div>'
def claim_jump(label='6만원 할인쿠폰 발급 안내'):
    return f'<a class="btn" href="/#coupon-claim">{e(label)}</a>'
# Main page: preserve former deep links and verified ownership meta tags.
home=f'''<section class="hero wrap" aria-labelledby="main-title">
<div class="hero-copy"><div class="kicker"><span class="dot"></span> 파트너 전용 추가 할인</div><h1 id="main-title">엔지니어랩 <br>시크릿코드</h1><p class="hero-desc">엔지니어랩 시크릿코드는 <strong>e7288</strong>입니다. 회원가입 시 시크릿코드 입력란에 등록하면 기본 할인 4만원에 제휴 추가 할인 2만원이 더해진 6만원 할인쿠폰을 받을 수 있습니다. 기존 회원도 제휴 페이지에서 같은 혜택을 받을 수 있습니다.</p><p class="hero-lead">기본 할인에 2만원 추가<br><strong class="hero-price">6만원</strong> 할인쿠폰</p><div class="code-field"><div><span>시크릿코드</span><strong id="secret-code">e7288</strong></div><button type="button" class="copy-button" data-copy="e7288" aria-label="시크릿코드 e7288 복사">코드 복사 <span aria-hidden="true">⧉</span></button></div><p class="copy-status" role="status" aria-live="polite"></p><div id="coupon-claim" class="claim-area"><p class="affiliate-note">{DISCLOSURE} <a href="/affiliate-disclosure/">안내</a></p>{partner()}<p class="hero-help">위 버튼을 누른 후 로그인하고 ‘특별 할인쿠폰 즉시 받기’를 선택하세요.</p></div></div>
<figure class="hero-art"><img src="/assets/images/secret-code-guide.webp" alt="엔지니어랩 회원가입 시 시크릿코드 입력란에 e7288을 입력하고 총 6만원 할인을 받는 안내 이미지" width="1200" height="1200" fetchpriority="high" decoding="async"><figcaption>시크릿코드 입력 방법 안내 이미지 · 실제 가입 화면과 다를 수 있습니다.</figcaption></figure></section>
<div class="trustline wrap"><span>시크릿코드 이용 안내</span><span>최종 수정일 <time datetime="{DATE}">{DATE.replace('-', '.')}</time></span></div>
<section class="benefit-band" id="compare"><div class="wrap benefit-inner"><div><span class="kicker">제휴 특별 혜택</span><h2>시크릿코드로 2만원 더 할인받기</h2><p>일반 홈페이지의 할인 안내에는 시크릿코드 혜택이 공개되어 있지 않습니다. 별도 제휴 페이지에서 추가 할인 혜택을 확인할 수 있습니다.</p></div><div class="benefit-math"><div><span>기본 할인</span><strong>40,000<small>원</small></strong></div><span class="operator" aria-hidden="true">+</span><div><span>제휴 추가 할인</span><strong>20,000<small>원</small></strong></div><span class="operator" aria-hidden="true">=</span><div class="sum"><span>최종 할인쿠폰 1장</span><strong>60,000<small>원</small></strong></div></div></div></section>
<section class="wrap home-section" id="members"><div class="section-head"><div><span class="kicker">쿠폰 발급</span><h2>시크릿코드 입력 및 쿠폰 발급 방법</h2></div><p>신규 회원과 기존 회원 모두 이용할 수 있습니다.</p></div><div class="member-grid"><section id="how-to" class="member-card"><div class="step-label">01 / 신규 회원</div><h3>회원가입할 때 코드 입력</h3><ol class="steps"><li>엔지니어랩 회원가입 화면으로 이동</li><li>시크릿코드 입력란에 <strong>e7288</strong> 입력</li><li>가입 완료 후 쿠폰함 확인</li></ol><a class="text-link" href="#secret-code">시크릿코드 복사 영역 ↑</a></section><section id="existing" class="member-card dark"><div class="step-label">02 / 기존 회원</div><h3>로그인 후 특별 할인쿠폰 발급</h3><ol class="steps"><li>상단 ‘{ANCHOR}’ 버튼 선택</li><li>기존 계정으로 로그인</li><li>‘특별 할인쿠폰 즉시 받기’ 선택</li></ol><a class="text-link" href="#coupon-claim">쿠폰 발급 버튼으로 이동 ↑</a></section></div><p class="section-note">회원가입 때 코드를 입력하지 않았다면 제휴 페이지에서 발급 가능 여부를 확인하세요. 강좌를 둘러보기 전에 쿠폰 발급 여부를 먼저 확인하는 것이 좋습니다.</p></section>
<section id="conditions" class="conditions-section"><div class="wrap home-section"><div class="section-head"><div><span class="kicker">쿠폰 이용 조건</span><h2>6만원 할인쿠폰 사용 전 확인 사항</h2></div><a class="text-link" href="/coupon/how-to-use/">엔지니어랩 할인쿠폰 상세 안내 ↗</a></div><div class="facts-grid"><div><span>할인 금액</span><strong>6만원</strong><p>쿠폰 한 장으로 발급</p></div><div><span>사용 기간</span><strong>30일</strong><p>발급일 기준</p></div><div><span>적용 제한</span><strong>1장</strong><p>상품당 한 장, 중복 불가</p></div><div><span>제외 대상</span><strong>교재</strong><p>대상 강좌에 적용</p></div></div></div></section>
<section class="wrap home-section" id="professors"><div class="section-head"><div><span class="kicker">교수진</span><h2>엔지니어랩 전기·소방 교수진</h2></div><p>목표 자격증에 맞는 교수와 강좌를 알아보세요.</p></div>{teacher_cards()}</section>
<section class="catalog-section" id="eligible"><div class="wrap home-section"><div class="section-head"><div><span class="kicker">할인 대상 상품</span><h2>시크릿코드 쿠폰 적용 강좌</h2></div><a class="text-link" href="/courses/">전체 상품명 확인 ↗</a></div><p>전기·소방·공기업 과정 중 20개 대상 상품을 종목과 교수별로 살펴볼 수 있습니다. 종합·필기·실기 등 세부 상품은 각 상세 페이지에서 확인하세요.</p>{course_cards(GROUPS)}<div id="checklist" class="checklist-inline"><strong>수강신청 전 확인</strong><span>필기·실기 구성</span><span>수강기간</span><span>교재비</span><span>쿠폰 적용 여부</span></div><p class="section-note">상품이 변경될 수 있으므로 결제 전 제휴 페이지의 ‘대상상품 보기’에서 최신 목록을 확인하세요. <a href="#coupon-claim">쿠폰 발급 영역으로 이동 ↑</a></p></div></section>
<section class="journal-section" id="summary"><div class="wrap home-section"><div class="section-head"><div><span class="kicker">자격증 정보</span><h2>시험과 학습에 필요한 정보</h2></div><a class="text-link" href="/blog/">게시판 전체보기 ↗</a></div>{postslist(POSTS[:6])}</div></section>
<section class="wrap home-section faq-section"><div class="faq-heading"><span class="kicker">FAQ</span><h2>시크릿코드 자주 묻는 질문</h2></div><div class="faq-list"><details><summary>엔지니어랩 시크릿코드는 무엇인가요?</summary><p>e7288은 제휴 추가 할인 혜택을 받을 때 사용하는 코드입니다. 회원가입 화면의 시크릿코드 입력란에 등록하면 대상 상품에 사용할 수 있는 6만원 쿠폰을 받을 수 있습니다.</p></details><details><summary>가입할 때 시크릿코드를 입력하지 않았다면?</summary><p><a href="#coupon-claim">상단 쿠폰 발급 영역</a>의 ‘{ANCHOR}’ 버튼을 누르고 로그인한 후 특별 할인쿠폰 즉시 받기를 선택하세요.</p></details><details><summary>6만원을 한 번에 할인받을 수 있나요?</summary><p>기본 할인 4만원과 추가 할인 2만원이 더해진 6만원 쿠폰 한 장이므로 적용 대상 상품에 사용할 수 있습니다.</p></details><details><summary>쿠폰 유효기간과 사용 조건은 무엇인가요?</summary><p>발급일로부터 30일이며 상품당 한 장만 적용할 수 있습니다. 교재는 제외되며 중복 적용은 불가합니다. <a href="/coupon/how-to-use/">엔지니어랩 할인쿠폰 사용 조건</a>에서 상세 내용을 확인하세요.</p></details></div></section>'''
register('/',NAME,'엔지니어랩 시크릿코드는 e7288입니다. 회원가입 시 입력하면 기본 4만원에 제휴 추가 2만원을 더한 6만원 할인쿠폰을 받을 수 있습니다. 기존 회원의 발급 방법과 조경필·김상훈·심승아·이종오 교수의 전기·소방·공기업 대상 강좌를 확인하세요.',home,kind='home',image='/assets/images/secret-code-guide.webp',image_alt='회원가입 시 시크릿코드 입력란에 e7288을 입력하고 6만원 할인 혜택을 받는 방법',updated=max([DATE]+[x['updated'] for x in POSTS]))
body='<p class="intro">엔지니어랩 할인쿠폰은 일반 기본 할인 4만원에 제휴 추가 할인 2만원을 더한 6만원 쿠폰 한 장으로 발급받을 수 있습니다. 회원가입 시 e7288을 등록하거나 제휴 페이지에서 발급받은 뒤 적용 대상 상품을 확인하세요.</p>'+section('할인쿠폰 발급 방법','신규 회원은 회원가입 시 시크릿코드 입력란에 e7288을 입력합니다. 기존 회원은 메인페이지의 ‘엔지니어랩 시크릿코드 - e7288 할인쿠폰’ 버튼으로 제휴 페이지에 접속한 뒤 로그인하고 특별 할인쿠폰 즉시 받기를 선택하세요.')+claim_jump()+section('6만원 쿠폰의 사용 조건','발급일부터 30일간 사용할 수 있으며 상품당 쿠폰 1개만 적용됩니다. 기본 4만원과 제휴 추가 2만원은 별도의 두 쿠폰이 아니라 한 장의 6만원 쿠폰에 포함됩니다. 교재는 제외되며 중복 적용은 불가능합니다. 교재는 별도 구매입니다.')+'<div class="tablewrap"><table><thead><tr><th>구분</th><th>일반 할인</th><th>제휴 할인</th></tr></thead><tbody><tr><th>쿠폰 금액</th><td>4만원</td><td>6만원</td></tr><tr><th>40만원 대상 강좌 예시</th><td>36만원</td><td>34만원</td></tr></tbody></table></div><p>위 금액은 실제 상품 가격이 아닌 계산 예시입니다. 다른 제한이 없고 해당 쿠폰을 적용할 수 있다고 가정했습니다.</p>'+section('수강신청 전에 대상 상품 확인','제휴 페이지의 대상상품 보기에서 결제하려는 상품이 포함되어 있는지 먼저 확인하세요. 필기, 실기, 종합 과정은 상품별로 적용 여부가 달라질 수 있습니다.')+cards(('/courses/','할인 대상 상품 20개 확인','교수·자격증·강좌별 상품 목록'))+section('쿠폰 유효기간 30일과 수강 시작일','할인쿠폰의 유효기간은 발급일부터 30일이며 강좌의 수강기간과는 별개입니다. 시험이 몇 달 뒤라도 이미 발급한 쿠폰의 만료일을 따로 확인해야 합니다. 쿠폰함에 표시된 실제 만료일과 사용 가능 상태가 우선입니다.','수강신청 전 목표 시험 회차, 필기·실기 준비 단계, 필요한 강좌의 수강 시작 기준과 수강 종료일을 확인하세요. 필요한 강좌를 결정한 뒤 만료 전에 쿠폰 적용 여부를 확인하고 결제하면 됩니다.',anchor='coupon-validity')+section('쿠폰 만료 후 재발급 여부','만료된 쿠폰을 동일한 조건으로 다시 발급받을 수 있다고 단정할 수 없습니다. 중복 계정을 만들기보다 엔지니어랩 고객센터에서 현재 계정의 발급 가능 여부를 확인하세요.',anchor='coupon-expired')+section('할인쿠폰이 결제에 적용되지 않을 때','쿠폰함에서 발급 여부를 확인하고 로그인한 계정이 동일한지 살펴보세요. 발급일과 만료일, 대상 상품, 중복 적용 제한을 차례로 확인합니다.','결제 화면에서 쿠폰을 선택할 수 있는지 확인하고, 적용 금액을 확인한 뒤 결제를 진행하세요. 이미 결제한 상품의 소급 할인이나 만료 후 재발급을 보장할 수 없으므로 엔지니어랩 고객센터에서 계정별 조건을 확인하세요.')+sources([{'url':SOURCE,'label':ANCHOR}])
register('/coupon/how-to-use/','엔지니어랩 할인쿠폰','엔지니어랩 할인쿠폰 6만원의 발급 방법, 시크릿코드 e7288 입력, 30일 유효기간과 만료일 확인, 재발급 여부 및 결제 적용 조건을 안내합니다. 기본 4만원에 제휴 2만원을 더한 쿠폰 한 장이며 대상 강좌에 적용됩니다.',body,updated='2026-12-07',image='/assets/images/coupon-how-to-use.webp',image_alt='회원가입 시 시크릿코드 e7288을 입력하여 6만원 할인받는 안내 이미지')
body='<p class="intro">시크릿코드로 발급한 할인쿠폰을 사용할 수 있는 전기·소방·공기업 대상 상품을 교수와 시험 종목별로 확인하세요. 상품의 종합·필기·실기 구분에 따라 필요한 강좌를 선택할 수 있습니다.</p>'+teacher_cards()+'<h2>할인 대상 상품 20개</h2>'+product_list(GROUPS)+p('결제 전 쿠폰 발급 페이지의 대상상품 보기에서 최신 적용 상품을 확인하세요.')+claim_jump()+cards(('/courses/electrician/','전기기사 인강 선택 안내','필기·실기 및 교수 비교'),('/coupon/how-to-use/','엔지니어랩 할인쿠폰','발급과 결제 적용 조건'))
register('/courses/','엔지니어랩 할인 대상 강좌','전기·소방·공기업 할인 대상 상품 20개를 교수진과 시험 종목별로 확인하세요. 종합·필기·실기 과정과 패키지를 비교할 수 있습니다.',body,updated=DATE)
for f in FACULTY:
    related=[g for g in GROUPS if f['name'] in g['teachers']]
    body=f'<div class="faculty-profile"><figure class="faculty-profile-photo"><img src="{e(f["photo"])}" alt="{e(f["name"])} 교수의 참고 이미지를 바탕으로 AI로 재구성한 프로필" width="800" height="800" decoding="async"></figure><div><span class="kicker">{e(f["field"])}</span><h2>{e(f["headline"])}</h2>{faculty_highlights(f)}</div></div><p class="intro">'+e(f['guide'])+'</p><h2>'+e(f['name'])+' 교수 할인 대상 강좌</h2>'+product_list(related)+section('강좌 선택 전에 확인할 사항','맛보기 강의와 실제 제공 강의 목록을 확인하고 학습 단계에 맞는 상품을 선택하세요. 수강기간, 교재, 질문 지원과 연장 조건은 실제 상품 안내를 기준으로 비교할 수 있습니다.')+claim_jump()+cards(('/courses/','전체 할인 대상 상품','다른 교수·종목 강좌'),('/coupon/how-to-use/','엔지니어랩 할인쿠폰','사용 조건 및 유효기간'))
    register(faculty_url(f),'엔지니어랩 '+f['name']+' 교수',f['name']+' 교수의 '+f['field']+' 담당 분야와 할인 대상 강좌를 확인하세요. '+f['guide'],body,updated=DATE,category=f['field'])
for g in GROUPS:
    items=''.join(f'<li id="product-{i}"><strong>{e(n)}</strong></li>' for i,n in enumerate(g['items'],1))
    related=[f for f in FACULTY if f['name'] in g['teachers']]
    body='<p class="intro">'+e(g['guide'])+'</p><section><h2>할인 적용 대상 상품명</h2><ul class="detail-products">'+items+'</ul></section>'+section('수강신청 전 비교할 항목','제공되는 필기·실기 강좌, 실제 수강 종료일, 교재 별도 구매 비용 및 연장 조건을 확인하세요. 상품명에 종합 또는 필기가 표시되더라도 상세 구성은 상품 안내를 기준으로 확인해야 합니다.','제휴 할인은 대상 상품에 적용되는 6만원 쿠폰입니다. 상품의 현재 판매 여부와 결제 시 적용 가능 여부는 제휴 페이지에서 확인할 수 있습니다.')+(' <h2>담당 교수 안내</h2>'+cards(*[(faculty_url(f),f['name']+' 교수',f['field']) for f in related]) if related else '')+claim_jump()+cards(('/courses/','다른 할인 대상 강좌','전체 상품 목록'),('/coupon/how-to-use/','엔지니어랩 할인쿠폰','발급 및 사용 조건'))
    register(group_url(g),'엔지니어랩 '+g['title'],g['title']+' 할인 대상 상품과 수강 선택 기준을 안내합니다. '+g['guide'],body,updated=DATE,category=g['field'])
# Preserve the independently edited course page from its durable JSON source.
_salary_path=ROOT/'content/salary-package.json'
if _salary_path.is_file():
    _salary=json.loads(_salary_path.read_text(encoding='utf-8'))
    PAGES['/courses/salary-package/'].update(title=_salary['title'],description=_salary['description'],body=_salary['body'],updated=_salary['updated'],image=_salary['image'],image_alt=_salary['image_alt'])
# Independently maintained Cho electrician course detail.
_cho=json.loads((ROOT/'content/cho-electrician.json').read_text(encoding='utf-8'))
assert (ROOT/_cho['image'].lstrip('/')).is_file()
PAGES['/courses/cho-electrician/'].update(**{k:_cho[k] for k in ('title','description','body','updated','image','image_alt','category','course_items')})
# Independently maintained electric-engineer comparison hub.
_electrician=json.loads((ROOT/'content/electrician-comparison.json').read_text(encoding='utf-8'))
assert (ROOT/_electrician['image'].lstrip('/')).is_file()
register('/courses/electrician/',_electrician['title'],_electrician['description'],_electrician['body'],updated=_electrician['updated'],image=_electrician['image'],image_alt=_electrician['image_alt'],category=_electrician['category'])
# Blog listing and independently crawlable article HTML.
register('/blog/','자격증 정보 게시판','전기·소방 자격증, 수강신청, 교육비 절약과 취업 준비에 관한 독립적인 정보 글을 최신 발행 순서로 확인할 수 있습니다.','<p class="intro">전기·소방 자격증 시험 준비, 강좌 선택과 교육비 절약에 관한 최신 정보를 확인하세요.</p>'+postslist(POSTS),kind='collection',updated=max([DATE]+[x['updated'] for x in POSTS]))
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
    body='<figure class="article-figure"><img class="article-image" src="'+e(x['image'])+'" alt="'+e(x['image_alt'])+'" width="1200" height="1200" decoding="async"><figcaption>게시글 내용 이해를 돕기 위한 이미지</figcaption></figure>'+article+cards(('/','시크릿코드 안내','신규·기존 회원 할인쿠폰 발급'),('/blog/','전체 게시글','다른 자격증 정보 확인'))
    register('/blog/'+x['slug']+'/',x['title'],x['description'],body,kind='article',date=x['date'],updated=x['updated'],category=x['category'],image=x['image'],image_alt=x['image_alt'],rss_body=article)
# Real, modest operational disclosures; no fabricated contact or credentials.
trust={
'/about/':('사이트 소개','엔지니어랩 시크릿코드는 자격증 시험 준비와 강좌 선택, 교육비 절약에 필요한 정보를 제공합니다.','엔지니어랩에서 제공하는 제휴 쿠폰의 발급 방법과 사용 조건을 안내하며, 전기·소방 자격증을 준비하는 분들이 수강 과정을 비교할 수 있도록 정보를 정리합니다.','엔지니어랩 공식 홈페이지가 아닌 별도 안내 사이트입니다. 이 사이트에서는 회원가입, 결제, 문의 접수 또는 개인정보 입력을 받지 않습니다. 쿠폰 발급과 수강신청은 엔지니어랩에서 진행됩니다.'),
'/editorial-policy/':('콘텐츠 작성 기준','자격증 시험과 강좌 정보를 확인할 수 있는 참고 자료를 함께 제공합니다.','자격증 시험 정보는 큐넷 등 공식 시행기관의 안내를 기준으로 작성합니다. 교수진의 경력과 강의 특징, 수강 과정은 엔지니어랩의 강좌 정보를 바탕으로 안내합니다. 교수진 소개 이미지는 실제 촬영 사진이 아닌 안내용 이미지입니다.','시험 일정과 상품 조건은 달라질 수 있으므로 실제 응시 및 결제 전 해당 기관의 최신 안내를 확인하세요.'),
'/corrections/':('정보 수정 안내','시험 일정과 강좌 및 쿠폰 조건은 변경될 수 있습니다.','공식 정보 변경이 확인되면 관련 내용을 갱신합니다. 게시글의 최종 수정일을 확인할 수 있습니다.','실제 응시자격과 시험 일정은 시행기관, 쿠폰 발급 및 결제 조건은 엔지니어랩의 최신 안내가 우선합니다.'),
'/affiliate-disclosure/':('제휴 관계 안내','엔지니어랩 시크릿코드 e7288을 통한 제휴 할인 혜택을 안내합니다.','이 사이트는 엔지니어랩 공식 홈페이지가 아닌 독립 제휴 안내 사이트입니다. 제휴코드와 링크를 통한 가입이나 구매에 따라 운영자에게 경제적 혜택이 발생할 수 있습니다.','쿠폰의 적용 대상, 사용기간 및 결제 조건은 엔지니어랩의 공식 안내를 따릅니다.'),
'/terms/':('이용 안내','자격증과 강좌를 알아볼 때 참고할 수 있는 정보를 제공합니다.','자격증 응시자격과 시험일정은 공식 시행기관의 안내를 확인하세요.','교육 상품의 결제, 환불, 수강 연장과 쿠폰 발급은 해당 교육기관에서 진행합니다.'),
}
for path,(title,desc,a,b) in trust.items():
    body='<p class="intro">'+e(desc)+'</p>'+p(a)+p(b)
    if path=='/about/':body+='<p>호스팅 서비스의 정보 처리에 관한 사항은 '+link('https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement','GitHub 개인정보 정책',True)+'에서 확인할 수 있습니다.</p>'
    if path=='/affiliate-disclosure/':body+=sources([{'url':SOURCE,'label':'엔지니어랩 공식 제휴 혜택'}])
    register(path,title,desc,body,updated=DATE)

def render(x):
    path=x['path']; url=BASE+path; kind=x.get('kind','page'); title=x['title']; desc=x['description']; full=title if kind=='home' else title+' | '+NAME
    graph=[{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':NAME,'inLanguage':'ko-KR','publisher':{'@id':BASE+'/#publisher'}},{'@type':'Organization','@id':BASE+'/#publisher','name':NAME,'url':BASE+'/','logo':BASE+'/assets/images/engineerlab-secret-code-logo.svg','description':'자격증 강좌와 할인쿠폰 정보를 제공하는 독립 안내 사이트'}]
    page={'@type':'CollectionPage' if kind=='collection' else 'WebPage','@id':url+'#webpage','url':url,'name':title,'description':desc,'isPartOf':{'@id':BASE+'/#website'},'inLanguage':'ko-KR','dateModified':x['updated']}
    if x.get('image'):page['primaryImageOfPage']={'@type':'ImageObject','url':BASE+x['image'],'width':1200,'height':1200}
    graph.append(page)
    crumbs=[('홈','/')]
    if kind=='article':crumbs.append(('자격증 정보 게시판','/blog/'))
    if path!='/':crumbs.append((title,path))
    if len(crumbs)>1:graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':t,'item':BASE+u} for i,(t,u) in enumerate(crumbs,1)]})
    if kind=='article':graph.append({'@type':'BlogPosting','@id':url+'#article','headline':title,'description':desc,'datePublished':x['date'],'dateModified':x['updated'],'image':BASE+x['image'],'author':{'@id':BASE+'/#publisher'},'publisher':{'@id':BASE+'/#publisher'},'mainEntityOfPage':{'@id':url+'#webpage'},'inLanguage':'ko-KR','articleSection':x['category']})
    if x.get('course_items'):
        graph.append({'@type':'ItemList','@id':url+'#courses','name':title,'itemListElement':[{'@type':'ListItem','position':i,'item':{'@type':'Course','name':item['name'],'url':item['url'],'description':item['description'],'provider':{'@type':'Organization','name':'엔지니어랩','url':'https://www.engineerlab.co.kr/'},'hasCourseInstance':{'@type':'CourseInstance','courseMode':'Online','instructor':{'@type':'Person','name':'조경필'}}}} for i,item in enumerate(x['course_items'],1)]})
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
    side='<div class="side"><h2>제휴 할인 안내</h2><p>시크릿코드 <strong>e7288</strong><br>6만원 할인쿠폰<br>기본 4만원 + 제휴 추가 2만원<br>상품당 한 장 적용</p>'+'<a class="btn" href="/#existing">쿠폰 발급 방법</a>'+'</div><div class="side"><h2>주요 안내</h2>'+''.join(link(u,t) for u,t in NAV)+'</div><div class="side"><h2>운영 정보</h2>'+''.join(link(u,t) for u,t in FOOT[:4])+'</div>'
    header_cta='<a class="btn header-cta" href="/#coupon-claim">쿠폰 발급 <span aria-hidden="true">↗</span></a>'
    header=f'''<header class="header"><div class="wrap header-inner"><a class="brand" href="/"><img src="/assets/images/engineerlab-secret-code-logo.svg" alt="" width="40" height="40"><span><strong>{e(NAME)}</strong><small>자격증 강좌와 할인쿠폰</small></span></a><nav class="nav" aria-label="주 메뉴">{nav}</nav>{header_cta}</div></header>'''
    foot=f'''<footer class="footer"><div class="wrap footer-grid"><div><a class="footer-brand" href="/">{e(NAME)}</a><p>전기·소방·공기업 수강 정보</p><p>© {e(NAME)}</p></div><nav aria-label="사이트 운영 안내">{footer}</nav></div></footer>'''
    if kind=='home': main=f'<main id="main" class="home">{x["body"]}</main>'
    else:
        category=f'<span class="kicker">{e(x.get("category") or ("자격증 정보" if kind=="collection" else "이용 안내" if path in dict(FOOT) else "수강 가이드"))}</span>'
        headline=f'<div class="page-heading"><nav class="crumb" aria-label="현재 위치">{crumb}</nav>{category}<h1>{e(title)}</h1><div class="meta">{date} · {e(NAME)}</div></div>'
        if path not in dict(FOOT):
            headline+=f'<p class="affiliate-note page-disclosure">{DISCLOSURE} <a href="/affiliate-disclosure/">안내</a></p>'
        if kind=='collection':
            cats=sorted(set(y['category'] for y in POSTS)); filters='<div class="filter-bar" hidden><div class="filter-buttons"><button type="button" data-filter="all" aria-pressed="true">전체</button>'+''.join(f'<button type="button" data-filter="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in cats)+'</div><label class="search-label"><span class="sr-only">게시글 검색</span><input type="search" id="post-search" placeholder="게시글 검색"></label></div><p id="post-empty" hidden>해당 조건의 게시글이 없습니다.</p>'
            intro, grid=x['body'].split('<div class="post-grid">',1)
            main=f'<main id="main" class="wrap listing">{headline}{intro}{filters}<div class="post-grid">{grid}</main>'
        elif path=='/courses/':
            main=f'<main id="main" class="wrap content-page course-page">{headline}<article class="reading-body">{x["body"]}</article></main>'
        else:
            cover=''
            if path=='/coupon/how-to-use/':cover=f'<figure class="article-figure"><img class="article-image" src="{e(x["image"])}" alt="{e(x["image_alt"])}" width="1200" height="1200" decoding="async"><figcaption>쿠폰 이용 안내 이미지 · 실제 화면과 다를 수 있습니다. 시크릿코드는 회원가입 시 입력합니다.</figcaption></figure>'
            relevant='' if path in dict(FOOT) else f'<div class="related-offer"><span class="kicker">파트너 전용 할인</span><h2>시크릿코드 e7288 · 6만원 할인쿠폰</h2><p>기본 4만원에 제휴 추가 할인 2만원이 더해집니다.</p>{claim_jump()}</div>'
            main=f'<main id="main" class="wrap content-page">{headline}<article class="reading-body">{cover}{x["body"]}</article>{relevant}</main>'
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(full)}</title>{head}<link rel="canonical" href="{e(url)}"><link rel="icon" href="/engineerlab-secret-code-favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="/assets/images/engineerlab-secret-code-logo.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><link rel="alternate" type="application/rss+xml" title="{e(NAME)}" href="/rss.xml"><link rel="stylesheet" href="/assets/css/renewal.def6cd68c0.css"><script type="application/ld+json">{data}</script><script src="/assets/js/site.13eb7a5db3.js" defer></script></head><body><a class="skip" href="#main">본문 바로가기</a>{header}{main}{foot}</body></html>'''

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
write('404.html','<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>페이지를 찾을 수 없습니다</title><link rel="stylesheet" href="/assets/css/renewal.def6cd68c0.css"></head><body><main class="wrap"><div class="not-found"><h1>페이지를 찾을 수 없습니다</h1><p>주소를 확인하거나 아래 메뉴를 이용하세요.</p><p><a href="/">홈으로 이동</a> · <a href="/blog/">게시판 보기</a></p></div></main></body></html>')
print(f'Generated {len(PAGES)} canonical pages, {len(POSTS)} blog posts, sitemap.xml, rss.xml.')
