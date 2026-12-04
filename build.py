from pathlib import Path
from html import escape as e
import json, re, datetime as dt
from email.utils import format_datetime
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parent
S=json.loads((ROOT/'content/site.json').read_text(encoding='utf-8'))
NAME=S['name']; BASE=S['url'].rstrip('/'); DATE=S['updated']; PARTNER=S['partner']; SOURCE=S['source']
NAV=[('/','시크릿코드'),('/coupon/how-to-use/','쿠폰 사용 안내'),('/courses/','강좌 안내'),('/blog/','자격증 정보 게시판')]
FOOT=[('/about/','사이트 소개'),('/editorial-policy/','콘텐츠 작성 기준'),('/corrections/','정보 수정 안내'),('/affiliate-disclosure/','제휴 안내'),('/terms/','이용 안내')]
PAGES={}
def link(url,label,external=False):
    return f'<a href="{e(url,quote=True)}"'+(' rel="'+('sponsored ' if 'partnerID=e7288' in url else '')+'noopener noreferrer" target="_blank"' if external else '')+f'>{e(label)}</a>'
def partner(label='엔지니어랩 할인쿠폰 발급'):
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
    return '<div class="post-grid">'+''.join(f'<article class="post-card" data-category="{e(x["category"])}"><a class="post-cover" href="/blog/{e(x["slug"])}/"><img src="{e(x["image"])}" alt="{e(x["image_alt"])}" width="1200" height="1200" loading="lazy" decoding="async"></a><div class="post-copy"><div class="tag">{e(x["category"])} <span>·</span> <time datetime="{x["date"]}">{x["date"].replace("-",".")}</time></div><h2><a href="/blog/{e(x["slug"])}/">{e(x["title"])}</a></h2><p>{e(x["description"])}</p><a class="text-link" href="/blog/{e(x["slug"])}/">자세히 보기 <span aria-hidden="true">↗</span></a></div></article>' for x in posts)+'</div>'
# Main page: preserve former deep links and verified ownership meta tags.
home=f'''<section class="hero wrap" aria-labelledby="main-title">
<div class="hero-copy"><div class="kicker"><span class="dot"></span> 엔지니어랩 파트너 전용 혜택</div><h1 id="main-title">엔지니어랩 <br>시크릿코드</h1><p class="hero-lead">기본 할인에 <strong>2만원을 더해</strong><br><strong class="hero-price">6만원</strong> 할인쿠폰을 받으세요.</p><p class="hero-desc">엔지니어랩 시크릿코드는 <strong>e7288</strong>입니다. 회원가입 시 시크릿코드 입력란에 입력하세요. 이미 가입했다면 제휴 페이지에서 로그인 후 특별 할인쿠폰을 발급받을 수 있습니다.</p><div class="code-field"><div><span>시크릿코드</span><strong id="secret-code">e7288</strong></div><button type="button" class="copy-button" data-copy="e7288" aria-label="시크릿코드 e7288 복사">코드 복사 <span aria-hidden="true">⧉</span></button></div><p class="copy-status" role="status" aria-live="polite"></p>{partner('엔지니어랩 시크릿코드 - e7288 할인쿠폰')}<p class="hero-help">제휴 페이지에서 로그인 후 ‘특별 할인쿠폰 즉시 받기’를 선택하세요.</p></div>
<figure class="hero-art"><img src="/assets/images/secret-code-guide.webp" alt="회원가입 시 시크릿코드 입력란에 e7288을 입력하면 기본 4만원과 추가 2만원을 합해 총 6만원을 할인받는 안내 이미지" width="1200" height="1200" fetchpriority="high" decoding="async"><figcaption>시크릿코드 입력 방법 안내 이미지 · 실제 가입 화면과 다를 수 있습니다.</figcaption></figure></section>
<div class="trustline wrap"><span>독립 제휴 안내 사이트 · 가입·구매 시 운영자에게 혜택이 발생할 수 있습니다. <a href="/affiliate-disclosure/">제휴 안내</a></span><span>최종 수정일 <time datetime="{DATE}">{DATE.replace('-', '.')}</time></span></div>
<section class="benefit-band" id="compare"><div class="wrap benefit-inner"><div><span class="kicker">할인 혜택 비교</span><h2>기본 할인보다 2만원 더 절약</h2><p>일반 홈페이지에는 별도 시크릿코드 혜택이 공개되어 있지 않습니다. 파트너 페이지에서 확인할 수 있는 추가 할인입니다.</p></div><div class="benefit-math"><div><span>일반 기본 할인</span><strong>40,000<small>원</small></strong></div><span class="operator" aria-hidden="true">+</span><div><span>제휴 추가 할인</span><strong>20,000<small>원</small></strong></div><span class="operator" aria-hidden="true">=</span><div class="sum"><span>최종 할인쿠폰 1장</span><strong>60,000<small>원</small></strong></div></div></div></section>
<section class="wrap home-section" id="members"><div class="section-head"><div><span class="kicker">쿠폰 발급</span><h2>할인쿠폰 받는 방법</h2></div><p>가입 여부에 따라 발급 방법이 달라집니다.</p></div><div class="member-grid"><section id="how-to" class="member-card"><div class="step-label">01 / 신규 회원</div><h3>회원가입할 때 코드 입력</h3><ol class="steps"><li>엔지니어랩 회원가입 화면으로 이동</li><li>시크릿코드 입력란에 <strong>e7288</strong> 입력</li><li>가입 완료 후 쿠폰함 확인</li></ol><a class="text-link" href="#secret-code">시크릿코드 확인 <span aria-hidden="true">↑</span></a></section><section id="existing" class="member-card dark"><div class="step-label">02 / 기존 회원</div><h3>로그인 후 특별 할인쿠폰 발급</h3><ol class="steps"><li>엔지니어랩 제휴 페이지 접속</li><li>기존 계정으로 로그인</li><li>‘특별 할인쿠폰 즉시 받기’ 선택</li></ol><a class="text-link" href="{PARTNER}" rel="sponsored noopener noreferrer" target="_blank">제휴 페이지 열기 <span aria-hidden="true">↗</span></a></section></div><p class="section-note">회원가입할 때 코드를 입력하지 않았다면 제휴 페이지에서 쿠폰 발급 가능 여부를 확인하세요.</p></section>
<section id="conditions" class="conditions-section"><div class="wrap home-section"><div class="section-head"><div><span class="kicker">이용 조건</span><h2>쿠폰 사용 전 확인하세요</h2></div><a class="text-link" href="/coupon/how-to-use/">쿠폰 적용 안내 ↗</a></div><div class="facts-grid"><div><span>할인 금액</span><strong>6만원</strong><p>할인쿠폰 한 장으로 발급</p></div><div><span>사용 기간</span><strong>30일</strong><p>발급일 기준</p></div><div><span>적용 제한</span><strong>1장</strong><p>상품당 한 장 적용</p></div><div><span>제외 상품</span><strong>교재·오프라인</strong><p>쿠폰 적용 제외 대상</p></div></div><div class="example"><div><h3>40만원 강좌의 결제 금액 예시</h3><p>쿠폰 적용 대상이며 다른 제한이 없다는 가정입니다.</p></div><div class="example-prices"><span>기본 할인 적용 <b>36만원</b></span><span>제휴 할인 적용 <b>34만원</b></span></div></div></div></section>
<section class="wrap home-section" id="eligible"><div class="section-head"><div><span class="kicker">강좌 안내</span><h2>자격증 강좌 알아보기</h2></div><a class="text-link" href="/courses/">전체 강좌 안내 ↗</a></div><div class="course-grid"><a class="course-tile featured" href="/courses/electrician/"><span class="course-symbol" aria-hidden="true">⚡</span><div><span>전기 자격증</span><h3>전기기사 인강</h3><p>필기·실기, 패스와 단과 과정 비교</p></div><span class="arrow" aria-hidden="true">↗</span></a><a class="course-tile" href="/courses/"><span class="course-symbol" aria-hidden="true">＋</span><div><span>전기·소방</span><h3>자격증 강좌 안내</h3><p>시험 종목과 수강 조건 확인</p></div><span class="arrow" aria-hidden="true">↗</span></a></div><div id="checklist" class="checklist-inline"><strong>수강신청 전 체크리스트</strong><span>필기·실기 구성</span><span>수강기간</span><span>교재비</span><span>쿠폰 적용 금액</span></div></section>
<section class="journal-section" id="summary"><div class="wrap home-section"><div class="section-head"><div><span class="kicker">자격증 정보</span><h2>시험과 학습에 필요한 정보</h2></div><a class="text-link" href="/blog/">게시판 전체보기 ↗</a></div>{postslist(POSTS[:6])}</div></section>
<section class="wrap home-section faq-section"><div class="faq-heading"><span class="kicker">FAQ</span><h2>자주 묻는 질문</h2><p>시크릿코드와 할인쿠폰에 관한 궁금증을 확인하세요.</p></div><div class="faq-list"><details><summary>시크릿코드는 어디에 입력하나요?</summary><p>엔지니어랩 회원가입 화면의 시크릿코드 입력란에 e7288을 입력하세요.</p></details><details><summary>기존 회원도 할인쿠폰을 받을 수 있나요?</summary><p>제휴 페이지에서 로그인한 후 특별 할인쿠폰 즉시 받기를 선택하세요. 계정별 발급 가능 여부는 공식 제휴 페이지에서 확인할 수 있습니다.</p></details><details><summary>6만원을 한 번에 할인받을 수 있나요?</summary><p>기본 4만원과 제휴 추가 2만원이 합쳐진 6만원 할인쿠폰 한 장입니다. 적용 대상 강좌라면 한 상품에 6만원을 할인받을 수 있습니다.</p></details><details><summary>쿠폰은 언제까지 사용할 수 있나요?</summary><p>발급일로부터 30일이며 실제 만료일은 쿠폰함에서 확인하세요.</p></details><details><summary>교재와 오프라인 과정도 할인되나요?</summary><p>교재와 오프라인 학원 과정은 제외됩니다.</p></details><details><summary>일반 홈페이지에도 시크릿코드 혜택이 나오나요?</summary><p>제휴 추가 할인은 별도의 파트너 페이지에서 확인할 수 있습니다.</p></details>
</div></section><section class="wrap home-source"><h2>정보 출처 및 제휴 안내</h2><p>쿠폰 발급 및 적용 조건은 <a href="{SOURCE}" rel="sponsored noopener noreferrer" target="_blank">엔지니어랩 공식 제휴 혜택</a>에서 확인할 수 있습니다. 이 사이트는 엔지니어랩 공식 홈페이지가 아니며, 제휴코드 또는 링크를 통한 가입·구매로 운영자에게 경제적 혜택이 발생할 수 있습니다.</p></section>'''
register('/',NAME,'엔지니어랩 시크릿코드는 e7288입니다. 기본 할인 4만원에 제휴 특별 할인 2만원이 더해진 6만원 할인쿠폰을 받을 수 있습니다. 신규 회원은 가입 시 코드를 입력하고 기존 회원은 제휴 페이지에서 로그인 후 쿠폰을 발급받으세요. 사용기간과 적용 조건도 확인할 수 있습니다.',home,kind='home',image='/assets/images/secret-code-guide.webp',image_alt='회원가입 시 시크릿코드 입력란에 e7288을 입력하고 6만원 할인 혜택을 받는 방법',updated=DATE)
body='<p class="intro">쿠폰이 발급되었는데 결제 화면에 할인 금액이 나타나지 않는다면 발급 상태, 만료일, 적용 상품, 중복 할인 제한을 순서대로 확인하세요.</p>'+section('쿠폰함에서 발급 상태 확인','가입 또는 제휴 페이지에서 발급한 쿠폰이 실제 계정에 등록되어 있는지 확인합니다. 로그인한 계정이 발급받은 계정과 같은지도 확인하세요.')+section('적용 대상과 유효기간 확인','공식 제휴 안내 기준 사용기간은 발급일로부터 30일입니다. 교재와 오프라인 학원 과정은 제외되며 상품당 한 장만 적용할 수 있습니다. 상품 상세 페이지와 결제 화면에서 해당 쿠폰을 선택할 수 있는지 확인하세요.')+section('다른 할인과 동시에 적용되지 않는 경우','기본 판매가, 이벤트 판매가, 쿠폰 적용 후 금액을 각각 확인하세요. 6만원 제휴 쿠폰에는 기본 4만원과 추가 2만원 할인이 이미 포함되어 있습니다. 다른 쿠폰과 중복 적용할 수 없습니다. 적용되지 않는 사유가 불분명하면 공식 고객센터에 문의하세요.')+cards(('/','신규·기존회원 쿠폰 발급','시크릿코드와 발급 절차'),('/blog/coupon-expiration-check/','쿠폰 만료일 관리','수강신청 일정과 유효기간 비교'))+sources([{'url':SOURCE,'label':'엔지니어랩 공식 제휴 안내'}])
register('/coupon/how-to-use/','엔지니어랩 할인쿠폰이 결제에 적용되지 않을 때','엔지니어랩 할인쿠폰이 결제에 적용되지 않는다면 계정의 발급 상태와 쿠폰 유효기간, 적용 상품, 다른 할인과의 중복 제한을 순서대로 확인하세요.',body,updated=DATE,image='/assets/images/coupon-how-to-use.webp',image_alt='시크릿코드 e7288과 기본 4만원에 추가 2만원이 더해진 할인 혜택 안내')
body='<p class="intro">전기·소방 자격증 강좌는 준비하는 시험과 학습 단계에 맞춰 비교해야 합니다. 현재 판매 중인 강좌와 쿠폰 적용 대상은 엔지니어랩 상품 안내에서 확인할 수 있습니다.</p>'+section('전기 분야','전기기사, 전기산업기사, 전기기능사 등의 시험 준비 목적을 구분하고 필기와 실기 구성, 응시자격, 학습기간을 비교하세요.')+cards(('/courses/electrician/','전기기사 강좌 안내','강좌 구성과 학습 단계'),('/blog/electric-course-selection/','전기기사 인강 선택 기준','수강기간과 교재 비교'))+section('소방 분야','소방설비기사 전기 분야와 기계 분야는 구분하여 강좌를 확인해야 합니다. 자신의 응시 종목에 맞는 강좌인지 공식 과정 안내에서 확인하세요.')+'<p>'+link('https://ef.engineerlab.co.kr/','엔지니어랩 공식 소방 과정',True)+'</p>'+sources([{'url':SOURCE,'label':'엔지니어랩 공식 제휴 및 대상 상품 안내'}])
register('/courses/','엔지니어랩 전기·소방 자격증 강좌 안내','전기기사, 전기산업기사, 전기기능사 및 소방설비기사 강좌를 알아볼 때 확인해야 할 시험 종목, 강좌 구성과 쿠폰 적용 조건을 소개합니다.',body,updated=DATE)
body='<p class="intro">엔지니어랩 전기기사 강좌는 자신의 필기·실기 준비 단계와 수강기간을 기준으로 비교하는 것이 좋습니다. 공식 제휴 페이지에는 2027 전기기사 1+1년 패스가 소개되어 있습니다.</p>'+section('패스와 단과 강좌를 비교하기','패스 상품은 실제 포함된 강좌 범위와 연장 조건을 확인해야 합니다. 실기만 준비하는 사람은 실기 단과 또는 전용 과정이 필요한지 비교하고, 처음 시작하는 사람은 필기와 실기 사이 학습 연계가 가능한지 살펴보세요.')+section('강사와 학습 지원 확인','공식 제휴 페이지에서는 전기 분야의 조경필, 김상훈 강사를 소개하고 있습니다. 강사 선택 시 맛보기 강의의 설명 방식과 학습 수준, 기출문제 해설 방식, 질문 지원 범위를 직접 확인하는 것이 좋습니다.')+section('최종 수강료 확인','강의 가격과 프로모션은 변경될 수 있습니다. 먼저 제휴 페이지에서 발급 가능 여부를 확인하고, 상품 상세 페이지에서 실제 적용 가능 쿠폰과 수강기간을 확인하세요.')+'<p>'+partner('엔지니어랩 전기기사 할인쿠폰')+'</p>'+cards(('/blog/electric-course-selection/','필기·실기 구성 비교','수강기간과 교재 확인'),('/coupon/how-to-use/','쿠폰 사용 조건','결제 적용 여부 확인'))+sources([{'url':SOURCE,'label':'엔지니어랩 공식 제휴 안내 (2026-12-04 확인)'},{'url':'https://www.q-net.or.kr/','label':'큐넷 국가기술자격 정보'}])
register('/courses/electrician/','엔지니어랩 전기기사 인강과 패스 선택 안내','엔지니어랩 전기기사 강좌를 선택할 때 필기·실기 포함 범위, 강사별 설명 방식, 수강기간과 연장 조건, 쿠폰 적용 여부를 비교하는 기준을 정리합니다.',body,updated=DATE)
# Blog listing and independently crawlable article HTML.
register('/blog/','자격증 정보 게시판','전기·소방 자격증, 수강신청, 교육비 절약과 취업 준비에 관한 독립적인 정보 글을 최신 발행 순서로 확인할 수 있습니다.','<p class="intro">전기·소방 자격증 시험 준비, 강좌 선택과 교육비 절약에 관한 최신 정보를 확인하세요.</p>'+postslist(POSTS),kind='collection',updated=max([DATE]+[x['updated'] for x in POSTS]))
for x in POSTS:
    article='<p class="intro">'+e(x['description'])+'</p>'+''.join(section(y['heading'],*y['paragraphs']) for y in x['sections'])+sources(x['sources'])
    body='<figure class="article-figure"><img class="article-image" src="'+e(x['image'])+'" alt="'+e(x['image_alt'])+'" width="1200" height="1200" decoding="async"><figcaption>게시글 내용 이해를 돕기 위한 이미지</figcaption></figure>'+article+cards(('/','시크릿코드 안내','신규·기존 회원 할인쿠폰 발급'),('/blog/','전체 게시글','다른 자격증 정보 확인'))
    register('/blog/'+x['slug']+'/',x['title'],x['description'],body,kind='article',date=x['date'],updated=x['updated'],category=x['category'],image=x['image'],image_alt=x['image_alt'],rss_body=article)
# Real, modest operational disclosures; no fabricated contact or credentials.
trust={
'/about/':('사이트 소개','엔지니어랩 시크릿코드는 자격증 시험 준비와 강좌 선택, 교육비 절약에 필요한 정보를 제공합니다.','엔지니어랩에서 제공하는 제휴 쿠폰의 발급 방법과 사용 조건을 안내하며, 전기·소방 자격증을 준비하는 분들이 수강 과정을 비교할 수 있도록 정보를 정리합니다.','엔지니어랩 공식 홈페이지와 별도로 운영됩니다. 이 사이트에서는 회원가입, 결제, 문의 접수 또는 개인정보 입력을 받지 않습니다. 쿠폰 발급과 수강신청은 엔지니어랩에서 진행됩니다.'),
'/editorial-policy/':('콘텐츠 작성 기준','자격증 시험과 강좌 정보를 확인할 수 있는 참고 자료를 함께 제공합니다.','시험 정보는 큐넷 등 시행기관의 자료를, 강좌와 할인 혜택은 교육기관의 상품 및 제휴 안내를 참고합니다.','시험 일정과 상품 조건은 달라질 수 있으므로 실제 응시 및 결제 전 해당 기관의 최신 안내를 확인하세요.'),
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
    graph=[{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':NAME,'inLanguage':'ko-KR','publisher':{'@id':BASE+'/#publisher'}},{'@type':'Organization','@id':BASE+'/#publisher','name':NAME,'url':BASE+'/','logo':BASE+'/assets/images/engineerlab-secret-code-logo.svg','description':'독립적인 제휴 정보 안내 사이트'}]
    page={'@type':'CollectionPage' if kind=='collection' else 'WebPage','@id':url+'#webpage','url':url,'name':title,'description':desc,'isPartOf':{'@id':BASE+'/#website'},'inLanguage':'ko-KR','dateModified':x['updated']}
    if x.get('image'):page['primaryImageOfPage']={'@type':'ImageObject','url':BASE+x['image'],'width':1200,'height':1200}
    graph.append(page)
    crumbs=[('홈','/')]
    if kind=='article':crumbs.append(('자격증 정보 게시판','/blog/'))
    if path!='/':crumbs.append((title,path))
    if len(crumbs)>1:graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':t,'item':BASE+u} for i,(t,u) in enumerate(crumbs,1)]})
    if kind=='article':graph.append({'@type':'BlogPosting','@id':url+'#article','headline':title,'description':desc,'datePublished':x['date'],'dateModified':x['updated'],'image':BASE+x['image'],'author':{'@id':BASE+'/#publisher'},'publisher':{'@id':BASE+'/#publisher'},'mainEntityOfPage':{'@id':url+'#webpage'},'inLanguage':'ko-KR','articleSection':x['category']})
    data=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<','\\u003c')
    meta=lambda n,v:f'<meta name="{n}" content="{e(v,quote=True)}">'
    prop=lambda n,v:f'<meta property="{n}" content="{e(v,quote=True)}">'
    head=''.join([meta('description',desc),meta('robots','index,follow,max-image-preview:large'),meta('application-name',NAME),meta('apple-mobile-web-app-title',NAME),meta('theme-color','#14263d'),prop('og:site_name',NAME),prop('og:title',full),prop('og:description',desc),prop('og:url',url),prop('og:type','article' if kind=='article' else 'website'),prop('og:locale','ko_KR'),meta('twitter:card','summary_large_image' if x.get('image') else 'summary'),meta('twitter:title',full),meta('twitter:description',desc)])
    if x.get('image'):head+=prop('og:image',BASE+x['image'])+prop('og:image:type','image/webp' if x['image'].endswith('.webp') else 'image/png')+prop('og:image:width','1200')+prop('og:image:height','1200')+prop('og:image:alt',x['image_alt'])+meta('twitter:image',BASE+x['image'])
    if kind=='article':head+=prop('article:published_time',x['date'])+prop('article:modified_time',x['updated'])
    if path=='/':head+=meta('naver-site-verification',S['naver_verification'])+meta('google-site-verification',S['google_verification'])
    nav=''.join(f'<a href="{u}"'+(' aria-current="page"' if path==u else '')+f'>{e(t)}</a>' for u,t in NAV)
    footer=''.join(link(u,t) for u,t in FOOT)+link('/sitemap.xml','사이트맵')+link('/rss.xml','RSS')
    crumb=' / '.join(link(u,t) if i<len(crumbs)-1 else e(t) for i,(t,u) in enumerate(crumbs))
    date=(f'작성일 <time datetime="{x["date"]}">{x["date"]}</time> · ' if x.get('date') else '')+f'최종 수정일 <time datetime="{x["updated"]}">{x["updated"]}</time>'
    side='<div class="side"><h2>제휴 할인 안내</h2><p>시크릿코드 <strong>e7288</strong><br>6만원 할인쿠폰<br>기본 4만원 + 제휴 추가 2만원<br>상품당 한 장 적용</p>'+'<a class="btn" href="/#existing">쿠폰 발급 방법</a>'+'</div><div class="side"><h2>주요 안내</h2>'+''.join(link(u,t) for u,t in NAV)+'</div><div class="side"><h2>운영 정보</h2>'+''.join(link(u,t) for u,t in FOOT[:4])+'</div>'
    header_cta='<a class="btn header-cta" href="/#members">쿠폰 발급 <span aria-hidden="true">↗</span></a>'
    header=f'''<header class="header"><div class="wrap header-inner"><a class="brand" href="/"><img src="/assets/images/engineerlab-secret-code-logo.svg" alt="" width="40" height="40"><span><strong>{e(NAME)}</strong><small>자격증 강좌와 제휴 할인</small></span></a><nav class="nav" aria-label="주 메뉴">{nav}</nav>{header_cta}</div></header>'''
    foot=f'''<footer class="footer"><div class="wrap footer-grid"><div><a class="footer-brand" href="/">{e(NAME)}</a><p>자격증 강좌와 제휴 할인 정보를 제공합니다.<br>엔지니어랩 공식 홈페이지가 아닌 독립 제휴 안내 사이트입니다.</p><p>© {e(NAME)}</p></div><nav aria-label="사이트 운영 안내">{footer}</nav></div></footer>'''
    if kind=='home': main=f'<main id="main" class="home">{x["body"]}</main>'
    else:
        category=f'<span class="kicker">{e(x.get("category") or ("자격증 정보" if kind=="collection" else "이용 안내" if path in dict(FOOT) else "수강 가이드"))}</span>'
        headline=f'<div class="page-heading"><nav class="crumb" aria-label="현재 위치">{crumb}</nav>{category}<h1>{e(title)}</h1><div class="meta">{date} · {e(NAME)}</div></div>'
        if kind=='collection':
            cats=sorted(set(y['category'] for y in POSTS)); filters='<div class="filter-bar" hidden><div class="filter-buttons"><button type="button" data-filter="all" aria-pressed="true">전체</button>'+''.join(f'<button type="button" data-filter="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in cats)+'</div><label class="search-label"><span class="sr-only">게시글 검색</span><input type="search" id="post-search" placeholder="게시글 검색"></label></div><p id="post-empty" hidden>해당 조건의 게시글이 없습니다.</p>'
            intro, grid=x['body'].split('<div class="post-grid">',1)
            main=f'<main id="main" class="wrap listing">{headline}{intro}{filters}<div class="post-grid">{grid}</main>'
        elif path=='/courses/':
            main=f'<main id="main" class="wrap content-page course-page">{headline}<article class="reading-body">{x["body"]}</article></main>'
        else:
            cover=''
            if path=='/coupon/how-to-use/':cover=f'<figure class="article-figure"><img class="article-image" src="{e(x["image"])}" alt="{e(x["image_alt"])}" width="1200" height="1200" decoding="async"><figcaption>쿠폰 이용 안내 이미지 · 실제 화면과 다를 수 있습니다. 시크릿코드는 회원가입 시 입력합니다.</figcaption></figure>'
            relevant='' if path in dict(FOOT) else f'<div class="related-offer"><span class="kicker">파트너 전용 할인</span><h2>시크릿코드 e7288 · 6만원 할인쿠폰</h2><p>기본 4만원에 제휴 추가 할인 2만원이 더해집니다.</p>{partner("엔지니어랩 할인쿠폰 발급")}</div>'
            main=f'<main id="main" class="wrap content-page">{headline}<article class="reading-body">{cover}{x["body"]}</article>{relevant}</main>'
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(full)}</title>{head}<link rel="canonical" href="{e(url)}"><link rel="icon" href="/engineerlab-secret-code-favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="/assets/images/engineerlab-secret-code-logo.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><link rel="alternate" type="application/rss+xml" title="{e(NAME)}" href="/rss.xml"><link rel="stylesheet" href="/assets/css/renewal-v5.1.css"><script type="application/ld+json">{data}</script><script src="/assets/js/site-v5.1.js" defer></script></head><body><a class="skip" href="#main">본문 바로가기</a>{header}{main}{foot}</body></html>'''

for path,x in PAGES.items():write(path.lstrip('/')+'index.html',render(x))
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
write('404.html','<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>페이지를 찾을 수 없습니다</title><link rel="stylesheet" href="/assets/css/renewal-v5.1.css"></head><body><main class="wrap"><div class="not-found"><h1>페이지를 찾을 수 없습니다</h1><p>주소를 확인하거나 아래 메뉴를 이용하세요.</p><p><a href="/">홈으로 이동</a> · <a href="/blog/">게시판 보기</a></p></div></main></body></html>')
print(f'Generated {len(PAGES)} canonical pages, {len(POSTS)} blog posts, sitemap.xml, rss.xml.')
